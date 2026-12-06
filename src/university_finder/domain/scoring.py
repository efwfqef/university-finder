"""Pure, deterministic matching and recommendation engine for University Finder."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from university_finder.catalog import (
    get_activities,
    get_countries,
    get_institutions,
    get_majors,
    get_subjects,
)
from university_finder.domain.budget import (
    build_cost_summary,
    get_effective_fx_rates,
    normalize_budget_to_usd,
)
from university_finder.domain.models import (
    ActivityId,
    ActivityInfo,
    BudgetFit,
    CountryProfile,
    CurrencyCode,
    DataFreshness,
    GradeTrack,
    Institution,
    InstitutionMatch,
    MajorMatch,
    MajorProgram,
    ProfileSummary,
    QuadrantSubjectSummary,
    QuizSubmission,
    RecommendationResponse,
    SubjectId,
    SubjectInfo,
    SubjectQuadrant,
    SubjectRating,
)

DEFAULT_SUBJECT_KNOWLEDGE: int = 3
DEFAULT_SUBJECT_ENJOYMENT: int = 3
TOP_MAJORS_PER_INSTITUTION: int = 3

_MAX_RAW_SUBJECT_SCORE: float = 5.5
_MAX_OVER_BUDGET_REFERENCE_USD: float = 75000.0
_QUADRANT_PRIORITY: dict[SubjectQuadrant, int] = {
    SubjectQuadrant.CORE_FIT: 0,
    SubjectQuadrant.GROWTH_PASSION: 1,
    SubjectQuadrant.CAPABLE_LOW_JOY: 2,
    SubjectQuadrant.EXPLORATORY: 3,
}


def classify_subject_quadrant(knowledge: int, enjoyment: int) -> SubjectQuadrant:
    """Classify a (knowledge, enjoyment) rating pair into one of 4 pedagogical quadrants."""
    if knowledge >= 4 and enjoyment >= 4:
        return SubjectQuadrant.CORE_FIT
    if enjoyment >= 4 and knowledge <= 3:
        return SubjectQuadrant.GROWTH_PASSION
    if knowledge >= 4 and enjoyment <= 2:
        return SubjectQuadrant.CAPABLE_LOW_JOY
    return SubjectQuadrant.EXPLORATORY


def build_rating_lookup(
    subject_ratings: Sequence[SubjectRating],
) -> dict[SubjectId, tuple[int, int]]:
    """Return a complete mapping for all 12 subjects, defaulting unrated subjects to (3, 3)."""
    lookup: dict[SubjectId, tuple[int, int]] = {
        subject_id: (DEFAULT_SUBJECT_KNOWLEDGE, DEFAULT_SUBJECT_ENJOYMENT)
        for subject_id in SubjectId
    }
    for rating in subject_ratings:
        lookup[rating.subject_id] = (rating.knowledge, rating.enjoyment)
    return lookup


def score_subject(knowledge: int, enjoyment: int) -> tuple[float, SubjectQuadrant]:
    """Compute normalized [0.0, 1.0] subject fit score and quadrant from knowledge & enjoyment."""
    quadrant = classify_subject_quadrant(knowledge, enjoyment)
    if quadrant == SubjectQuadrant.CORE_FIT:
        raw = 0.55 * enjoyment + 0.45 * knowledge + 0.5
    elif quadrant == SubjectQuadrant.GROWTH_PASSION:
        raw = 0.65 * enjoyment + 0.35 * knowledge
    elif quadrant == SubjectQuadrant.CAPABLE_LOW_JOY:
        raw = max(0.0, 0.60 * enjoyment + 0.40 * knowledge - 0.5)
    else:
        raw = 0.55 * enjoyment + 0.45 * knowledge
    normalized = max(0.0, min(1.0, raw / _MAX_RAW_SUBJECT_SCORE))
    return normalized, quadrant


def _build_subject_name_map(subjects: Sequence[SubjectInfo] | None) -> dict[SubjectId, str]:
    subject_list = subjects if subjects is not None else get_subjects()
    names = {subject.id: subject.name for subject in subject_list}
    for subject_id in SubjectId:
        names.setdefault(subject_id, subject_id.value.replace("_", " ").title())
    return names


def _build_activity_name_map(activities: Sequence[ActivityInfo] | None) -> dict[ActivityId, str]:
    activity_list = activities if activities is not None else get_activities()
    names = {activity.id: activity.name for activity in activity_list}
    for activity_id in ActivityId:
        names.setdefault(activity_id, activity_id.value.replace("_", " ").title())
    return names


def _normalize_tokens(items: Sequence[str]) -> set[str]:
    return {item.strip().casefold() for item in items if item.strip()}


def _country_matches_tokens(country: CountryProfile, tokens: set[str]) -> bool:
    candidates = {
        country.cca2.casefold(),
        country.cca3.casefold(),
        country.name.casefold(),
        country.region.casefold(),
    }
    return bool(candidates & tokens)


def build_profile_summary(
    submission: QuizSubmission,
    *,
    subjects: Sequence[SubjectInfo] | None = None,
    ranked_majors: Sequence[MajorMatch] | None = None,
) -> ProfileSummary:
    """Summarize dominant subject quadrants and top career clusters for a student profile."""
    subject_list = subjects if subjects is not None else get_subjects()
    subject_names = _build_subject_name_map(subject_list)
    ratings = build_rating_lookup(submission.subject_ratings)

    summaries = [
        QuadrantSubjectSummary(
            subject_id=subject_id,
            subject_name=subject_names[subject_id],
            knowledge=knowledge,
            enjoyment=enjoyment,
            quadrant=classify_subject_quadrant(knowledge, enjoyment),
        )
        for subject_id, (knowledge, enjoyment) in ratings.items()
    ]

    non_exploratory = [
        item for item in summaries if item.quadrant != SubjectQuadrant.EXPLORATORY
    ]
    if non_exploratory:
        dominant_subjects = sorted(
            non_exploratory,
            key=lambda item: (
                _QUADRANT_PRIORITY[item.quadrant],
                -(item.enjoyment + item.knowledge),
                -item.enjoyment,
                item.subject_id.value,
            ),
        )
    else:
        dominant_subjects = sorted(
            summaries,
            key=lambda item: (
                -(item.enjoyment + item.knowledge),
                -item.enjoyment,
                item.subject_id.value,
            ),
        )[:4]

    majors_for_clusters = (
        ranked_majors
        if ranked_majors is not None
        else rank_majors(submission, subjects=subject_list, limit=5)
    )
    career_clusters: list[str] = []
    for match in majors_for_clusters[:5]:
        cluster = match.major.field_cluster
        if cluster not in career_clusters:
            career_clusters.append(cluster)

    return ProfileSummary(
        dominant_quadrant_subjects=dominant_subjects,
        career_clusters=career_clusters,
    )


def score_major(
    major: MajorProgram,
    submission: QuizSubmission,
    *,
    rating_map: Mapping[SubjectId, tuple[int, int]] | None = None,
    subject_names: Mapping[SubjectId, str] | None = None,
    activity_names: Mapping[ActivityId, str] | None = None,
) -> MajorMatch:
    """Score a single MajorProgram against a QuizSubmission with reasons and caution notes."""
    ratings = rating_map if rating_map is not None else build_rating_lookup(
        submission.subject_ratings
    )
    subj_names = subject_names if subject_names is not None else _build_subject_name_map(None)
    act_names = activity_names if activity_names is not None else _build_activity_name_map(None)

    ordered_weights = sorted(
        major.subject_weights.items(),
        key=lambda entry: (-entry[1], entry[0].value),
    )

    total_weight = sum(weight for _, weight in ordered_weights)
    weighted_sum = 0.0
    for subject_id, weight in ordered_weights:
        knowledge, enjoyment = ratings[subject_id]
        norm_score, _ = score_subject(knowledge, enjoyment)
        weighted_sum += weight * norm_score
    weighted_subject_fit = weighted_sum / total_weight if total_weight > 0.0 else 0.0

    user_acts = set(submission.preferred_activities)
    major_acts = set(major.activity_affinities)
    if user_acts and major_acts:
        activity_overlap = len(user_acts & major_acts) / min(len(user_acts), len(major_acts))
    else:
        activity_overlap = 0.0

    burnout_penalty = 0.0
    gap_penalty = 0.0
    match_reasons: list[str] = []
    caution_notes: list[str] = []

    for subject_id, weight in ordered_weights:
        knowledge, enjoyment = ratings[subject_id]
        quadrant = classify_subject_quadrant(knowledge, enjoyment)
        subject_name = subj_names.get(subject_id, subject_id.value)

        if weight >= 0.5:
            if quadrant == SubjectQuadrant.CORE_FIT:
                match_reasons.append(
                    f"Strongest Core Fit: high mastery ({knowledge}/5) and high enjoyment "
                    f"({enjoyment}/5) in {subject_name}."
                )
            elif quadrant == SubjectQuadrant.GROWTH_PASSION:
                match_reasons.append(
                    f"Growth Fit: strong enjoyment ({enjoyment}/5) in {subject_name} "
                    f"({knowledge}/5 knowledge); foundation/bridging modules will elevate mastery."
                )

        if quadrant == SubjectQuadrant.CAPABLE_LOW_JOY:
            burnout_penalty += 6.0 * weight
            caution_notes.append(
                f"Burnout Caution: strong ability in {subject_name} ({knowledge}/5) "
                f"but low enjoyment ({enjoyment}/5) — verify applied electives or adjacent tracks."
            )
        elif knowledge <= 2 and enjoyment <= 2 and weight >= 0.7:
            gap_penalty += 3.0 * weight
            caution_notes.append(
                f"Prerequisite Gap: {major.name} relies heavily on {subject_name} "
                f"({knowledge}/5 knowledge, {enjoyment}/5 enjoyment)."
            )

    matched_activities = [
        act_names.get(activity_id, activity_id.value)
        for activity_id in major.activity_affinities
        if activity_id in user_acts
    ]
    if matched_activities:
        match_reasons.append(
            f"Activity synergy: connects with {', '.join(matched_activities)}."
        )

    if submission.grade_track not in major.grade_tracks:
        track_labels = ", ".join(track.value for track in major.grade_tracks)
        caution_notes.append(
            f"Track note: {major.name} is listed for {track_labels} rather than "
            f"{submission.grade_track.value}."
        )

    if not match_reasons:
        focus = major.typical_study_focus.strip().rstrip(".")
        if focus:
            match_reasons.append(
                f"Exploratory {submission.grade_track.value} fit in {major.field_cluster}: "
                f"{focus}."
            )
        else:
            match_reasons.append(
                f"Exploratory {submission.grade_track.value} fit in {major.field_cluster}."
            )

    caution_penalty = min(18.0, min(14.0, burnout_penalty) + min(6.0, gap_penalty))
    raw_score = 75.0 * weighted_subject_fit + 25.0 * activity_overlap - caution_penalty
    final_score = round(max(0.0, min(100.0, raw_score)), 2)

    return MajorMatch(
        major=major,
        score=final_score,
        match_reasons=match_reasons,
        caution_notes=caution_notes,
    )


def rank_majors(
    submission: QuizSubmission,
    *,
    majors: Sequence[MajorProgram] | None = None,
    subjects: Sequence[SubjectInfo] | None = None,
    activities: Sequence[ActivityInfo] | None = None,
    limit: int | None = None,
) -> list[MajorMatch]:
    """Rank track-eligible majors deterministically for a QuizSubmission."""
    major_list = list(majors) if majors is not None else list(get_majors())
    if not major_list:
        return []

    eligible = [major for major in major_list if submission.grade_track in major.grade_tracks]
    candidates = eligible if eligible else major_list

    ratings = build_rating_lookup(submission.subject_ratings)
    subject_names = _build_subject_name_map(subjects)
    activity_names = _build_activity_name_map(activities)

    matches = [
        score_major(
            major,
            submission,
            rating_map=ratings,
            subject_names=subject_names,
            activity_names=activity_names,
        )
        for major in candidates
    ]
    matches.sort(key=lambda match: (-match.score, match.major.id))

    if limit is not None:
        return matches[: max(0, limit)]
    return matches


def score_institution(
    institution: Institution,
    country: CountryProfile,
    submission: QuizSubmission,
    *,
    major_match_map: Mapping[str, MajorMatch] | None = None,
    normalized_budget_usd: float | None = None,
    effective_fx_rates: Mapping[str, float] | None = None,
    activity_names: Mapping[ActivityId, str] | None = None,
    preferred_regions: set[str] | None = None,
) -> InstitutionMatch:
    """Score a single Institution against a QuizSubmission with cost summary and explanations."""
    fx_map = (
        dict(effective_fx_rates)
        if effective_fx_rates is not None
        else get_effective_fx_rates()
    )
    budget_usd = (
        normalized_budget_usd
        if normalized_budget_usd is not None
        else normalize_budget_to_usd(
            submission.budget_amount,
            submission.budget_period,
            submission.currency,
            fx_map,
        )
    )
    majors_map = (
        major_match_map
        if major_match_map is not None
        else {match.major.id: match for match in rank_majors(submission)}
    )
    act_names = activity_names if activity_names is not None else _build_activity_name_map(None)

    offered_matches = [
        majors_map[major_id]
        for major_id in institution.offered_major_ids
        if major_id in majors_map
        and submission.grade_track in majors_map[major_id].major.grade_tracks
    ]
    offered_matches.sort(key=lambda match: (-match.score, match.major.id))
    top_majors = offered_matches[:TOP_MAJORS_PER_INSTITUTION]

    if top_majors:
        avg_top = sum(match.score for match in top_majors) / len(top_majors)
        major_component = 0.30 * top_majors[0].score + 0.05 * avg_top
    else:
        major_component = 0.0

    cost_summary = build_cost_summary(
        institution.annual_cost_usd,
        user_annual_budget_usd=budget_usd,
        display_currency=submission.currency,
        fx_rates=fx_map,
        scholarship_note=institution.scholarship_note,
        part_time_work_note=institution.part_time_work_note,
    )

    if cost_summary.budget_fit == BudgetFit.WITHIN_BUDGET:
        budget_component = 25.0
    elif cost_summary.budget_fit == BudgetFit.STRETCH:
        budget_component = 16.0
    else:
        cost_ratio = min(
            1.0,
            cost_summary.annual_usd.annual_total / _MAX_OVER_BUDGET_REFERENCE_USD,
        )
        budget_component = round(max(1.0, 5.0 - 4.0 * cost_ratio), 2)

    pref_countries = _normalize_tokens(submission.preferred_countries)
    country_matched = False
    if not pref_countries:
        country_component = 15.0
    elif _country_matches_tokens(country, pref_countries):
        country_component = 15.0
        country_matched = True
    elif preferred_regions and country.region.casefold() in preferred_regions:
        country_component = 7.0
    else:
        country_component = 3.0

    user_acts = set(submission.preferred_activities)
    inst_acts = set(institution.campus_activities)
    if not user_acts:
        activity_component = 7.5
    elif inst_acts:
        activity_component = (
            15.0 * len(user_acts & inst_acts) / min(len(user_acts), len(inst_acts))
        )
    else:
        activity_component = 0.0

    pref_langs = _normalize_tokens(submission.preferred_languages)
    matched_langs = [
        lang
        for lang in institution.instruction_languages
        if lang.strip().casefold() in pref_langs
    ]
    if not pref_langs or not institution.instruction_languages:
        language_component = 2.5
    else:
        inst_langs_cf = [lang.strip().casefold() for lang in institution.instruction_languages]
        if inst_langs_cf[0] in pref_langs:
            language_component = 5.0
        elif any(lang in pref_langs for lang in inst_langs_cf[1:]):
            language_component = 3.5
        else:
            language_component = 0.0

    pref_tags = set(submission.lifestyle_tags)
    matched_tags = [tag for tag in submission.lifestyle_tags if tag in institution.lifestyle_tags]
    if not pref_tags:
        lifestyle_component = 2.5
    else:
        lifestyle_component = 5.0 * len(pref_tags & set(institution.lifestyle_tags)) / len(
            pref_tags
        )

    total_score = (
        major_component
        + budget_component
        + country_component
        + activity_component
        + language_component
        + lifestyle_component
    )
    final_score = round(max(0.0, min(100.0, total_score)), 2)

    currency_code = submission.currency.value
    match_reasons: list[str] = []
    if top_majors:
        best_major = top_majors[0]
        match_reasons.append(
            f"Top major match: {best_major.major.name} ({best_major.score:.0f}/100)."
        )
    if cost_summary.budget_fit == BudgetFit.WITHIN_BUDGET:
        surplus = max(0.0, cost_summary.budget_delta_display)
        match_reasons.append(
            f"Within budget ({cost_summary.display.annual_total:,.0f} {currency_code}/yr; "
            f"{surplus:,.0f} {currency_code} under target)."
        )
    if country_matched:
        match_reasons.append(
            f"Preferred country match: {country.name} ({institution.city})."
        )
    if matched_langs:
        match_reasons.append(
            f"Instruction available in {', '.join(matched_langs)}."
        )
    if matched_tags:
        match_reasons.append(
            f"Lifestyle fit: {', '.join(tag.value for tag in matched_tags)}."
        )
    matched_act_names = [
        act_names.get(activity_id, activity_id.value)
        for activity_id in institution.campus_activities
        if activity_id in user_acts
    ]
    if matched_act_names:
        match_reasons.append(
            f"Campus activities match: {', '.join(matched_act_names)}."
        )
    if not match_reasons:
        match_reasons.append(
            f"Eligible {submission.grade_track.value} {institution.pathway_type} "
            f"pathway in {country.name}."
        )

    caution_notes: list[str] = []
    age_rule = institution.schedule.what_is_required.age_and_guardian_rule
    if submission.grade_track == GradeTrack.POST_9TH:
        caution_notes.append(f"Post-9th minor/guardian rule: {age_rule}")
    else:
        caution_notes.append(f"Post-11th entry/bridge rule: {age_rule}")

    if cost_summary.budget_fit == BudgetFit.STRETCH:
        shortfall = abs(cost_summary.budget_delta_display)
        caution_notes.append(
            f"Stretch budget: {shortfall:,.0f} {currency_code}/yr above target "
            "(within 15% stretch margin)."
        )
    elif cost_summary.budget_fit == BudgetFit.OVER_BUDGET:
        shortfall = abs(cost_summary.budget_delta_display)
        caution_notes.append(
            f"Over budget by {shortfall:,.0f} {currency_code}/yr — "
            "review scholarships or part-time work options."
        )

    if pref_langs and not matched_langs:
        caution_notes.append(
            f"Language mismatch: taught in {', '.join(institution.instruction_languages)}."
        )

    if pref_countries and not submission.strict_country_filter and not country_matched:
        caution_notes.append(
            f"Outside selected countries ({country.name}); included via soft filter."
        )

    if top_majors and top_majors[0].caution_notes:
        caution_notes.append(top_majors[0].caution_notes[0])

    return InstitutionMatch(
        institution=institution,
        country=country,
        score=final_score,
        match_reasons=match_reasons,
        caution_notes=caution_notes,
        top_majors=top_majors,
        cost_summary=cost_summary,
    )


def rank_institutions(
    submission: QuizSubmission,
    *,
    institutions: Sequence[Institution] | None = None,
    countries: Sequence[CountryProfile] | None = None,
    major_matches: Sequence[MajorMatch] | None = None,
    fx_rates: Mapping[CurrencyCode | str, float] | None = None,
    normalized_budget_usd: float | None = None,
    activities: Sequence[ActivityInfo] | None = None,
    limit: int | None = None,
) -> list[InstitutionMatch]:
    """Rank track-eligible institutions deterministically with strict country & budget gates."""
    institution_list = list(institutions) if institutions is not None else list(get_institutions())
    country_list = list(countries) if countries is not None else list(get_countries())
    country_map = {country.cca2.casefold(): country for country in country_list}

    effective_fx_rates = get_effective_fx_rates(fx_rates)
    budget_usd = (
        normalized_budget_usd
        if normalized_budget_usd is not None
        else normalize_budget_to_usd(
            submission.budget_amount,
            submission.budget_period,
            submission.currency,
            effective_fx_rates,
        )
    )

    resolved_major_matches = (
        list(major_matches)
        if major_matches is not None
        else rank_majors(submission, activities=activities)
    )
    major_match_map = {
        match.major.id: match
        for match in resolved_major_matches
        if submission.grade_track in match.major.grade_tracks
    }

    pref_countries = _normalize_tokens(submission.preferred_countries)
    preferred_regions = {
        country.region.casefold()
        for country in country_list
        if pref_countries and _country_matches_tokens(country, pref_countries)
    }
    activity_names = _build_activity_name_map(activities)

    results: list[InstitutionMatch] = []
    for institution in institution_list:
        if institution.grade_track != submission.grade_track:
            continue

        country = country_map.get(institution.country_code.casefold())
        if country is None:
            continue

        if (
            submission.strict_country_filter
            and pref_countries
            and not _country_matches_tokens(country, pref_countries)
        ):
            continue

        match = score_institution(
            institution,
            country,
            submission,
            major_match_map=major_match_map,
            normalized_budget_usd=budget_usd,
            effective_fx_rates=effective_fx_rates,
            activity_names=activity_names,
            preferred_regions=preferred_regions,
        )

        if (
            submission.max_budget_filter_only
            and match.cost_summary.budget_fit != BudgetFit.WITHIN_BUDGET
        ):
            continue

        results.append(match)

    results.sort(
        key=lambda match: (
            -match.score,
            match.cost_summary.annual_usd.annual_total,
            match.institution.id,
        )
    )

    if limit is not None:
        return results[: max(0, limit)]
    return results


def recommend(
    submission: QuizSubmission,
    *,
    countries: Sequence[CountryProfile] | None = None,
    subjects: Sequence[SubjectInfo] | None = None,
    activities: Sequence[ActivityInfo] | None = None,
    majors: Sequence[MajorProgram] | None = None,
    institutions: Sequence[Institution] | None = None,
    fx_rates: Mapping[CurrencyCode | str, float] | None = None,
    data_freshness: DataFreshness = DataFreshness.BUILTIN_FALLBACK,
    major_limit: int | None = None,
    institution_limit: int | None = None,
) -> RecommendationResponse:
    """Produce a complete RecommendationResponse for a student QuizSubmission."""
    effective_fx_rates = get_effective_fx_rates(fx_rates)
    normalized_budget_usd = normalize_budget_to_usd(
        submission.budget_amount,
        submission.budget_period,
        submission.currency,
        effective_fx_rates,
    )

    all_ranked_majors = rank_majors(
        submission,
        majors=majors,
        subjects=subjects,
        activities=activities,
    )
    profile_summary = build_profile_summary(
        submission,
        subjects=subjects,
        ranked_majors=all_ranked_majors,
    )
    ranked_institutions = rank_institutions(
        submission,
        institutions=institutions,
        countries=countries,
        major_matches=all_ranked_majors,
        fx_rates=effective_fx_rates,
        normalized_budget_usd=normalized_budget_usd,
        activities=activities,
        limit=institution_limit,
    )

    recommended_majors = (
        all_ranked_majors[: max(0, major_limit)]
        if major_limit is not None
        else all_ranked_majors
    )

    return RecommendationResponse(
        normalized_annual_budget_usd=normalized_budget_usd,
        display_currency=submission.currency,
        fx_rates=effective_fx_rates,
        data_freshness=data_freshness,
        profile_summary=profile_summary,
        recommended_majors=recommended_majors,
        recommended_institutions=ranked_institutions,
    )
