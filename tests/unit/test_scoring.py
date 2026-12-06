"""Unit tests for the pure matching and recommendation engine."""

from __future__ import annotations

import pytest

from tests.conftest import make_subject_ratings
from university_finder.catalog import (
    PRESET_MAP,
    PRESETS,
    get_countries,
    get_institutions,
    get_majors,
)
from university_finder.domain import (
    ActivityId,
    BudgetFit,
    BudgetPeriod,
    CurrencyCode,
    DataFreshness,
    GradeTrack,
    LifestyleTag,
    MajorProgram,
    QuizSubmission,
    RecommendationResponse,
    SubjectId,
    SubjectQuadrant,
    SubjectRating,
)
from university_finder.domain.budget import build_cost_breakdown
from university_finder.domain.scoring import (
    DEFAULT_SUBJECT_ENJOYMENT,
    DEFAULT_SUBJECT_KNOWLEDGE,
    TOP_MAJORS_PER_INSTITUTION,
    build_rating_lookup,
    classify_subject_quadrant,
    rank_institutions,
    rank_majors,
    recommend,
    score_institution,
    score_subject,
)

pytestmark = pytest.mark.unit


# ---------------------------------------------------------------------------
# Group A: Profile Diversity & Hard Grade-Track Gate
# ---------------------------------------------------------------------------


def test_distinct_recommendations_across_diverse_profiles(
    stem_robotics_9th_profile: QuizSubmission,
    bio_global_health_11th_profile: QuizSubmission,
    arts_culinary_low_budget_9th_profile: QuizSubmission,
) -> None:
    stem_resp = recommend(stem_robotics_9th_profile)
    bio_resp = recommend(bio_global_health_11th_profile)
    arts_resp = recommend(arts_culinary_low_budget_9th_profile)

    top_majors = {
        stem_resp.recommended_majors[0].major.id,
        bio_resp.recommended_majors[0].major.id,
        arts_resp.recommended_majors[0].major.id,
    }
    top_insts = {
        stem_resp.recommended_institutions[0].institution.id,
        bio_resp.recommended_institutions[0].institution.id,
        arts_resp.recommended_institutions[0].institution.id,
    }
    assert len(top_majors) == 3
    assert len(top_insts) == 3

    assert stem_resp.recommended_majors[0].major.id in {
        "software_engineering_ai",
        "robotics_mechatronics",
    }
    assert bio_resp.recommended_majors[0].major.id in {
        "biotechnology_life_sciences",
        "medicine_premed_health",
    }
    assert arts_resp.recommended_majors[0].major.id in {
        "media_film_graphic_arts",
        "culinary_hospitality_mgmt",
        "ux_digital_product_design",
    }


def test_hard_grade_track_gate_post_9th_excludes_post_11th(
    stem_robotics_9th_profile: QuizSubmission,
) -> None:
    preset_9th = PRESET_MAP["preset-9th"].submission
    for submission in (stem_robotics_9th_profile, preset_9th):
        response = recommend(submission)
        assert response.recommended_institutions
        assert len(response.recommended_institutions) <= len(
            get_institutions(grade_track=GradeTrack.POST_9TH)
        )
        for match in response.recommended_institutions:
            assert match.institution.grade_track == GradeTrack.POST_9TH


def test_hard_grade_track_gate_post_11th_excludes_post_9th(
    bio_global_health_11th_profile: QuizSubmission,
) -> None:
    preset_11th = PRESET_MAP["preset-11th"].submission
    for submission in (bio_global_health_11th_profile, preset_11th):
        response = recommend(submission)
        assert response.recommended_institutions
        assert len(response.recommended_institutions) <= len(
            get_institutions(grade_track=GradeTrack.POST_11TH)
        )
        for match in response.recommended_institutions:
            assert match.institution.grade_track == GradeTrack.POST_11TH


def test_all_presets_produce_valid_recommendations() -> None:
    assert len(PRESETS) == 3
    for preset in PRESETS:
        response = recommend(preset.submission)
        assert isinstance(response, RecommendationResponse)
        assert response.display_currency == preset.submission.currency
        assert response.data_freshness == DataFreshness.BUILTIN_FALLBACK
        assert len(response.recommended_majors) > 0
        assert len(response.recommended_institutions) > 0
        for inst_match in response.recommended_institutions:
            assert inst_match.institution.grade_track == preset.submission.grade_track
            assert len(inst_match.top_majors) <= TOP_MAJORS_PER_INSTITUTION


def test_major_track_prioritization_with_single_track_injected_major() -> None:
    base_inst = get_institutions(grade_track=GradeTrack.POST_11TH)[0]
    major_9th_only = MajorProgram(
        id="synthetic_9th_only",
        name="Synthetic 9th-Only Track",
        field_cluster="STEM",
        description="Restricted to post-9th students.",
        grade_tracks=[GradeTrack.POST_9TH],
        subject_weights={SubjectId.MATHEMATICS: 1.0, SubjectId.COMPUTER_SCIENCE: 1.0},
        activity_affinities=[ActivityId.ROBOTICS_CODING],
        career_outcomes=["Technician"],
    )
    major_11th_only = MajorProgram(
        id="synthetic_11th_only",
        name="Synthetic 11th-Only Track",
        field_cluster="STEM",
        description="Designed for post-11th students.",
        grade_tracks=[GradeTrack.POST_11TH],
        subject_weights={SubjectId.BIOLOGY: 0.7, SubjectId.CHEMISTRY: 0.7},
        activity_affinities=[ActivityId.RESEARCH_OLYMPIADS],
        career_outcomes=["Biomedical Researcher"],
    )
    injected_inst = base_inst.model_copy(
        update={"offered_major_ids": ["synthetic_9th_only", "synthetic_11th_only"]}
    )
    submission = QuizSubmission(
        grade_track=GradeTrack.POST_11TH,
        subject_ratings=make_subject_ratings(
            {SubjectId.MATHEMATICS: (5, 5), SubjectId.COMPUTER_SCIENCE: (5, 5)}
        ),
        preferred_activities=[ActivityId.ROBOTICS_CODING],
        budget_amount=40000.0,
    )

    ranked = rank_majors(submission, majors=[major_9th_only, major_11th_only])
    assert [m.major.id for m in ranked] == ["synthetic_11th_only"]

    inst_matches = rank_institutions(
        submission,
        institutions=[injected_inst],
        major_matches=ranked,
    )
    assert len(inst_matches) == 1
    assert [m.major.id for m in inst_matches[0].top_majors] == ["synthetic_11th_only"]


# ---------------------------------------------------------------------------
# Group B: Two-Axis Knowledge vs. Enjoyment Matrix & Explanations
# ---------------------------------------------------------------------------


def test_high_knowledge_low_enjoyment_burnout_caution_and_ranking(
    burnout_high_k_low_e_profile: QuizSubmission,
) -> None:
    response = recommend(burnout_high_k_low_e_profile)
    scores_by_id = {m.major.id: m for m in response.recommended_majors}

    bio_score = scores_by_id["biotechnology_life_sciences"].score
    med_score = scores_by_id["medicine_premed_health"].score
    art_score = scores_by_id["media_film_graphic_arts"].score
    sw_score = scores_by_id["software_engineering_ai"].score
    rob_score = scores_by_id["robotics_mechatronics"].score
    mech_score = scores_by_id["mechanical_aerospace_eng"].score

    assert min(bio_score, med_score, art_score) > max(sw_score, rob_score, mech_score)
    for stem_id in ("software_engineering_ai", "robotics_mechatronics", "mechanical_aerospace_eng"):
        notes = " ".join(scores_by_id[stem_id].caution_notes).lower()
        assert "burnout" in notes or "low enjoyment" in notes

    quadrants_by_subj = {
        s.subject_id: s.quadrant for s in response.profile_summary.dominant_quadrant_subjects
    }
    assert quadrants_by_subj[SubjectId.MATHEMATICS] == SubjectQuadrant.CAPABLE_LOW_JOY
    assert quadrants_by_subj[SubjectId.PHYSICS] == SubjectQuadrant.CAPABLE_LOW_JOY
    assert quadrants_by_subj[SubjectId.COMPUTER_SCIENCE] == SubjectQuadrant.CAPABLE_LOW_JOY
    assert quadrants_by_subj[SubjectId.ART_DESIGN] == SubjectQuadrant.GROWTH_PASSION
    assert quadrants_by_subj[SubjectId.BIOLOGY] == SubjectQuadrant.GROWTH_PASSION


def test_core_fit_vs_growth_passion_quadrants() -> None:
    core_profile = QuizSubmission(
        grade_track=GradeTrack.POST_11TH,
        subject_ratings=make_subject_ratings(
            {SubjectId.COMPUTER_SCIENCE: (5, 5), SubjectId.MATHEMATICS: (5, 5)}
        ),
        preferred_activities=[ActivityId.ROBOTICS_CODING],
        budget_amount=40000.0,
    )
    growth_profile = QuizSubmission(
        grade_track=GradeTrack.POST_11TH,
        subject_ratings=make_subject_ratings(
            {SubjectId.COMPUTER_SCIENCE: (2, 5), SubjectId.MATHEMATICS: (2, 5)}
        ),
        preferred_activities=[ActivityId.ROBOTICS_CODING],
        budget_amount=40000.0,
    )

    core_majors = rank_majors(core_profile)
    growth_majors = rank_majors(growth_profile)

    assert core_majors[0].major.id == "software_engineering_ai"
    assert growth_majors[0].major.id == "software_engineering_ai"
    assert core_majors[0].score > growth_majors[0].score
    assert any("Growth Fit" in reason for reason in growth_majors[0].match_reasons)
    assert any("Core Fit" in reason for reason in core_majors[0].match_reasons)


def test_prerequisite_gap_caution_note() -> None:
    submission = QuizSubmission(
        grade_track=GradeTrack.POST_11TH,
        subject_ratings=make_subject_ratings(
            {SubjectId.BIOLOGY: (1, 1), SubjectId.CHEMISTRY: (2, 2)}
        ),
        budget_amount=30000.0,
    )
    majors_by_id = {m.major.id: m for m in rank_majors(submission)}
    for major_id in ("medicine_premed_health", "biotechnology_life_sciences"):
        match = majors_by_id[major_id]
        assert 0.0 <= match.score <= 100.0
        assert any("Prerequisite Gap" in note for note in match.caution_notes)


def test_all_ones_exploratory_profile(
    exploratory_all_ones_profile: QuizSubmission,
) -> None:
    response = recommend(exploratory_all_ones_profile)
    assert len(response.recommended_majors) == len(get_majors())
    assert len(response.recommended_institutions) > 0

    for major_match in response.recommended_majors:
        assert 0.0 <= major_match.score <= 100.0
        assert len(major_match.match_reasons) >= 1
        assert any("Prerequisite Gap" in note for note in major_match.caution_notes)

    for inst_match in response.recommended_institutions:
        assert 0.0 <= inst_match.score <= 100.0
        assert len(inst_match.match_reasons) >= 1

    assert response.profile_summary.dominant_quadrant_subjects
    for item in response.profile_summary.dominant_quadrant_subjects:
        assert item.quadrant == SubjectQuadrant.EXPLORATORY


def test_all_fives_profile_saturates_within_bounds() -> None:
    submission = QuizSubmission(
        grade_track=GradeTrack.POST_11TH,
        subject_ratings=make_subject_ratings(default_k=5, default_e=5),
        preferred_activities=list(ActivityId),
        budget_amount=100000.0,
        preferred_languages=["English"],
        lifestyle_tags=list(LifestyleTag),
    )
    response = recommend(submission)
    assert len(response.profile_summary.dominant_quadrant_subjects) == len(SubjectId)
    for item in response.profile_summary.dominant_quadrant_subjects:
        assert item.quadrant == SubjectQuadrant.CORE_FIT

    for major_match in response.recommended_majors:
        assert 0.0 <= major_match.score <= 100.0
        assert major_match.caution_notes == []

    for inst_match in response.recommended_institutions:
        assert 0.0 <= inst_match.score <= 100.0


def test_unrated_subjects_default_to_neutral_three_three() -> None:
    empty_sub = QuizSubmission(
        grade_track=GradeTrack.POST_9TH,
        subject_ratings=[],
        budget_amount=20000.0,
    )
    explicit_three_sub = QuizSubmission(
        grade_track=GradeTrack.POST_9TH,
        subject_ratings=make_subject_ratings(default_k=3, default_e=3),
        budget_amount=20000.0,
    )
    assert recommend(empty_sub) == recommend(explicit_three_sub)

    bio_only_sub = QuizSubmission(
        grade_track=GradeTrack.POST_9TH,
        subject_ratings=[SubjectRating(subject_id=SubjectId.BIOLOGY, knowledge=5, enjoyment=5)],
        budget_amount=20000.0,
    )
    baseline_map = {m.major.id: m.score for m in rank_majors(empty_sub)}
    bio_map = {m.major.id: m.score for m in rank_majors(bio_only_sub)}
    assert bio_map["biotechnology_life_sciences"] > baseline_map["biotechnology_life_sciences"]


def test_institution_match_reasons_and_caution_notes_populated(
    stem_robotics_9th_profile: QuizSubmission,
    burnout_high_k_low_e_profile: QuizSubmission,
) -> None:
    stem_resp = recommend(stem_robotics_9th_profile)
    for match in stem_resp.recommended_institutions:
        assert len(match.match_reasons) >= 1
        assert any("Post-9th minor/guardian rule:" in note for note in match.caution_notes)

    burnout_resp = recommend(burnout_high_k_low_e_profile)
    assert any(
        any("Post-11th entry/bridge rule:" in note for note in match.caution_notes)
        for match in burnout_resp.recommended_institutions
    )


# ---------------------------------------------------------------------------
# Group C: Budget Accounting, Zero Budget, KRW 30M & Filter Modes
# ---------------------------------------------------------------------------


def test_budget_fit_ranking_order() -> None:
    base_inst = get_institutions(grade_track=GradeTrack.POST_11TH)[0]
    country = next(c for c in get_countries() if c.cca2 == base_inst.country_code)
    submission = QuizSubmission(
        grade_track=GradeTrack.POST_11TH,
        subject_ratings=make_subject_ratings(),
        budget_amount=20000.0,
    )
    major_map = {m.major.id: m for m in rank_majors(submission)}

    inst_within = base_inst.model_copy(
        update={
            "id": "inst-within",
            "annual_cost_usd": build_cost_breakdown(
                tuition_fees=10000.0,
                travel_commute=1500.0,
                food=4500.0,
                entertainment=1000.0,
                activities=1000.0,
            ),
        }
    )
    inst_stretch = base_inst.model_copy(
        update={
            "id": "inst-stretch",
            "annual_cost_usd": build_cost_breakdown(
                tuition_fees=14000.0,
                travel_commute=1500.0,
                food=4500.0,
                entertainment=1000.0,
                activities=1000.0,
            ),
        }
    )
    inst_over = base_inst.model_copy(
        update={
            "id": "inst-over",
            "annual_cost_usd": build_cost_breakdown(
                tuition_fees=25000.0,
                travel_commute=1500.0,
                food=4500.0,
                entertainment=1000.0,
                activities=1000.0,
            ),
        }
    )

    ranked = rank_institutions(
        submission,
        institutions=[inst_over, inst_stretch, inst_within],
        countries=[country],
        major_matches=list(major_map.values()),
    )
    assert [m.institution.id for m in ranked] == ["inst-within", "inst-stretch", "inst-over"]
    assert ranked[0].cost_summary.budget_fit == BudgetFit.WITHIN_BUDGET
    assert ranked[1].cost_summary.budget_fit == BudgetFit.STRETCH
    assert ranked[2].cost_summary.budget_fit == BudgetFit.OVER_BUDGET
    assert ranked[0].score > ranked[1].score > ranked[2].score


def test_zero_budget_profile_no_divide_by_zero(
    zero_budget_11th_profile: QuizSubmission,
) -> None:
    response = recommend(zero_budget_11th_profile)
    assert response.normalized_annual_budget_usd == 0.0
    assert response.recommended_institutions

    by_id = {m.institution.id: m for m in response.recommended_institutions}
    for match in response.recommended_institutions:
        assert match.cost_summary.budget_fit == BudgetFit.OVER_BUDGET
        assert match.cost_summary.budget_delta_display < 0.0

    # Holding major/activity/tags constant, lower-cost options score strictly higher
    # under zero budget (no division by zero, monotonic cost penalty).
    berlin_inst = by_id["inst-de-fu-berlin"].institution
    utoronto_inst = by_id["inst-ca-utoronto"].institution
    country_de = next(c for c in get_countries() if c.cca2 == "DE")
    low_cost_inst = utoronto_inst.model_copy(
        update={
            "id": "inst-low-cost-clone",
            "country_code": "DE",
            "annual_cost_usd": berlin_inst.annual_cost_usd,
        }
    )
    high_cost_inst = utoronto_inst.model_copy(
        update={
            "id": "inst-high-cost-clone",
            "country_code": "DE",
        }
    )
    ranked_clones = rank_institutions(
        zero_budget_11th_profile,
        institutions=[high_cost_inst, low_cost_inst],
        countries=[country_de],
        major_matches=response.recommended_majors,
    )
    assert [m.institution.id for m in ranked_clones] == [
        "inst-low-cost-clone",
        "inst-high-cost-clone",
    ]
    assert ranked_clones[0].score > ranked_clones[1].score


def test_krw_30_million_validation_and_scoring() -> None:
    submission = QuizSubmission(
        grade_track=GradeTrack.POST_11TH,
        subject_ratings=make_subject_ratings(),
        budget_amount=30_000_000.0,
        budget_period=BudgetPeriod.ANNUAL,
        currency=CurrencyCode.KRW,
    )
    response = recommend(submission)
    assert response.normalized_annual_budget_usd == pytest.approx(22473.59, abs=0.01)
    assert response.display_currency == CurrencyCode.KRW

    by_id = {m.institution.id: m for m in response.recommended_institutions}
    assert by_id["inst-nl-uva"].cost_summary.budget_fit == BudgetFit.WITHIN_BUDGET
    assert by_id["inst-fr-sciences-po"].cost_summary.budget_fit == BudgetFit.STRETCH
    assert by_id["inst-nl-tu-delft"].cost_summary.budget_fit == BudgetFit.OVER_BUDGET


def test_max_budget_filter_only_keeps_within_budget_only(
    arts_culinary_low_budget_9th_profile: QuizSubmission,
) -> None:
    filtered = arts_culinary_low_budget_9th_profile.model_copy(
        update={"max_budget_filter_only": True}
    )
    response = recommend(filtered)
    ids = {m.institution.id for m in response.recommended_institutions}
    assert "inst-fr-lycee-paul-augier" in ids
    assert "inst-nl-roc-amsterdam" in ids
    assert "inst-ie-ballyfermot-fe" not in ids
    for match in response.recommended_institutions:
        assert match.cost_summary.budget_fit == BudgetFit.WITHIN_BUDGET


def test_monthly_vs_annual_budget_equivalence() -> None:
    monthly_sub = QuizSubmission(
        grade_track=GradeTrack.POST_9TH,
        subject_ratings=make_subject_ratings({SubjectId.COMPUTER_SCIENCE: (5, 5)}),
        preferred_activities=[ActivityId.ROBOTICS_CODING],
        budget_amount=1500.0,
        budget_period=BudgetPeriod.MONTHLY,
        currency=CurrencyCode.USD,
        preferred_countries=["DE", "JP"],
    )
    annual_sub = monthly_sub.model_copy(
        update={"budget_amount": 18000.0, "budget_period": BudgetPeriod.ANNUAL}
    )
    monthly_resp = recommend(monthly_sub)
    annual_resp = recommend(annual_sub)
    assert monthly_resp == annual_resp


def test_five_category_cost_invariant_preserved_on_recommendations() -> None:
    for currency, amount in (
        (CurrencyCode.EUR, 25000.0),
        (CurrencyCode.JPY, 4_000_000.0),
        (CurrencyCode.KRW, 30_000_000.0),
    ):
        sub = QuizSubmission(
            grade_track=GradeTrack.POST_11TH,
            subject_ratings=make_subject_ratings(),
            budget_amount=amount,
            currency=currency,
        )
        response = recommend(sub)
        for match in response.recommended_institutions:
            disp = match.cost_summary.display
            assert disp.currency == currency
            expected_annual = round(
                disp.tuition_fees
                + disp.travel_commute
                + disp.food
                + disp.entertainment
                + disp.activities,
                2,
            )
            assert disp.annual_total == expected_annual
            assert disp.monthly_total == round(disp.annual_total / 12.0, 2)


# ---------------------------------------------------------------------------
# Group D: Country/Region, Language, Lifestyle, Activities & Determinism
# ---------------------------------------------------------------------------


def test_strict_country_filter_isolates_matching_countries() -> None:
    sub = QuizSubmission(
        grade_track=GradeTrack.POST_9TH,
        subject_ratings=make_subject_ratings(),
        budget_amount=25000.0,
        preferred_countries=["JP", "DE"],
        strict_country_filter=True,
    )
    response = recommend(sub)
    assert response.recommended_institutions
    assert {m.institution.country_code for m in response.recommended_institutions} == {"JP", "DE"}


def test_strict_country_filter_zero_matches_returns_empty_gracefully() -> None:
    sub = QuizSubmission(
        grade_track=GradeTrack.POST_11TH,
        subject_ratings=make_subject_ratings({SubjectId.BIOLOGY: (4, 5)}),
        budget_amount=30000.0,
        preferred_countries=["ZZ"],
        strict_country_filter=True,
    )
    response = recommend(sub)
    assert response.recommended_institutions == []
    assert len(response.recommended_majors) == len(get_majors())


def test_soft_country_filter_boosts_preferred_but_keeps_global() -> None:
    sub = QuizSubmission(
        grade_track=GradeTrack.POST_11TH,
        subject_ratings=make_subject_ratings(),
        budget_amount=50000.0,
        preferred_countries=["JP"],
        strict_country_filter=False,
    )
    response = recommend(sub)
    country_codes = {m.institution.country_code for m in response.recommended_institutions}
    assert "JP" in country_codes
    assert len(country_codes) > 1

    # Compare identical synthetic institutions in JP vs GB
    base_inst = get_institutions(grade_track=GradeTrack.POST_11TH)[0]
    jp_country = next(c for c in get_countries() if c.cca2 == "JP")
    gb_country = next(c for c in get_countries() if c.cca2 == "GB")
    jp_score = score_institution(base_inst, jp_country, sub).score
    gb_score = score_institution(base_inst, gb_country, sub).score
    assert jp_score > gb_score


def test_country_case_insensitive_and_region_matching() -> None:
    lower_sub = QuizSubmission(
        grade_track=GradeTrack.POST_9TH,
        subject_ratings=make_subject_ratings(),
        budget_amount=30000.0,
        preferred_countries=["jp", " de "],
        strict_country_filter=True,
    )
    lower_resp = recommend(lower_sub)
    assert {m.institution.country_code for m in lower_resp.recommended_institutions} == {"JP", "DE"}

    europe_sub = QuizSubmission(
        grade_track=GradeTrack.POST_11TH,
        subject_ratings=make_subject_ratings(),
        budget_amount=50000.0,
        preferred_countries=["Europe"],
        strict_country_filter=True,
    )
    europe_resp = recommend(europe_sub)
    european_codes = {"GB", "DE", "NL", "FR", "CH", "IE", "CZ", "PL"}
    assert europe_resp.recommended_institutions
    assert {
        m.institution.country_code for m in europe_resp.recommended_institutions
    } <= european_codes


def test_empty_countries_activities_languages_open_worldwide() -> None:
    sub = QuizSubmission(
        grade_track=GradeTrack.POST_11TH,
        subject_ratings=make_subject_ratings(),
        preferred_activities=[],
        budget_amount=60000.0,
        preferred_countries=[],
        preferred_languages=[],
        lifestyle_tags=[],
    )
    response = recommend(sub)
    assert len(response.recommended_institutions) == len(
        get_institutions(grade_track=GradeTrack.POST_11TH)
    )


def test_activity_overlap_shifts_major_and_institution_ranking() -> None:
    tech_sub = QuizSubmission(
        grade_track=GradeTrack.POST_9TH,
        subject_ratings=make_subject_ratings(default_k=3, default_e=3),
        preferred_activities=[ActivityId.ROBOTICS_CODING, ActivityId.GAMING_ESPORTS],
        budget_amount=30000.0,
    )
    culinary_sub = tech_sub.model_copy(
        update={"preferred_activities": [ActivityId.MAKER_CULINARY, ActivityId.OUTDOOR_TRAVEL]}
    )
    tech_resp = recommend(tech_sub)
    culinary_resp = recommend(culinary_sub)

    assert tech_resp.recommended_majors[0].major.id != culinary_resp.recommended_majors[0].major.id
    assert (
        tech_resp.recommended_institutions[0].institution.id
        != culinary_resp.recommended_institutions[0].institution.id
    )


def test_institution_language_and_lifestyle_tag_alignment() -> None:
    french_sub = QuizSubmission(
        grade_track=GradeTrack.POST_11TH,
        subject_ratings=make_subject_ratings(),
        budget_amount=60000.0,
        preferred_languages=["French"],
    )
    inst_map = {inst.id: inst for inst in get_institutions(grade_track=GradeTrack.POST_11TH)}
    country_map = {c.cca2: c for c in get_countries()}

    sciences_po = inst_map["inst-fr-sciences-po"]
    utoronto = inst_map["inst-ca-utoronto"]
    base_inst = sciences_po.model_copy(
        update={
            "instruction_languages": ["French", "English"],
            "annual_cost_usd": utoronto.annual_cost_usd,
            "offered_major_ids": utoronto.offered_major_ids,
            "campus_activities": utoronto.campus_activities,
            "lifestyle_tags": utoronto.lifestyle_tags,
        }
    )
    # Primary French ('French', 'English') vs CA country having French but inst only ('English')
    fr_match = score_institution(
        base_inst,
        country_map["FR"],
        french_sub,
    )
    ca_match = score_institution(
        base_inst.model_copy(
            update={"country_code": "CA", "instruction_languages": ["English"]}
        ),
        country_map["CA"],
        french_sub,
    )
    assert fr_match.score > ca_match.score
    assert any("French" in reason for reason in fr_match.match_reasons)

    # Secondary language match (3.5) vs primary language match (5.0)
    secondary_match = score_institution(
        base_inst.model_copy(update={"instruction_languages": ["English", "French"]}),
        country_map["FR"],
        french_sub,
    )
    assert fr_match.score > secondary_match.score > ca_match.score

    # Non-matching language awards 0 without crashing
    klingon_sub = french_sub.model_copy(update={"preferred_languages": ["Klingon"]})
    klingon_match = score_institution(base_inst, country_map["FR"], klingon_sub)
    assert any("Language mismatch:" in note for note in klingon_match.caution_notes)

    # Lifestyle tags evaluate against institution.lifestyle_tags (ASU & UBC have MILD_CLIMATE)
    mild_sub = QuizSubmission(
        grade_track=GradeTrack.POST_11TH,
        subject_ratings=make_subject_ratings(),
        budget_amount=60000.0,
        lifestyle_tags=[LifestyleTag.MILD_CLIMATE],
    )
    mild_resp = recommend(mild_sub)
    mild_by_id = {m.institution.id: m for m in mild_resp.recommended_institutions}
    assert any("mild-climate" in r for r in mild_by_id["inst-us-asu"].match_reasons)
    assert any("mild-climate" in r for r in mild_by_id["inst-ca-ubc"].match_reasons)


def test_deterministic_ordering_and_score_bounds(
    bio_global_health_11th_profile: QuizSubmission,
) -> None:
    first = recommend(bio_global_health_11th_profile)
    second = recommend(bio_global_health_11th_profile)
    assert first == second

    for m in first.recommended_majors:
        assert 0.0 <= m.score <= 100.0
    for inst in first.recommended_institutions:
        assert 0.0 <= inst.score <= 100.0


def test_subject_quadrant_scoring_normalization_and_helpers() -> None:
    assert classify_subject_quadrant(5, 5) == SubjectQuadrant.CORE_FIT
    assert classify_subject_quadrant(3, 5) == SubjectQuadrant.GROWTH_PASSION
    assert classify_subject_quadrant(5, 1) == SubjectQuadrant.CAPABLE_LOW_JOY
    assert classify_subject_quadrant(3, 3) == SubjectQuadrant.EXPLORATORY

    s55, q55 = score_subject(5, 5)
    s44, q44 = score_subject(4, 4)
    assert q55 == SubjectQuadrant.CORE_FIT
    assert q44 == SubjectQuadrant.CORE_FIT
    assert s55 == 1.0
    assert 0.0 <= s44 < s55

    lookup = build_rating_lookup(
        [SubjectRating(subject_id=SubjectId.MATHEMATICS, knowledge=5, enjoyment=4)]
    )
    assert len(lookup) == len(SubjectId)
    assert lookup[SubjectId.MATHEMATICS] == (5, 4)
    assert lookup[SubjectId.BIOLOGY] == (DEFAULT_SUBJECT_KNOWLEDGE, DEFAULT_SUBJECT_ENJOYMENT)

    # major_limit should slice recommended_majors without starving institution top_majors
    limited = recommend(
        QuizSubmission(
            grade_track=GradeTrack.POST_11TH,
            subject_ratings=make_subject_ratings({SubjectId.BIOLOGY: (5, 5)}),
            budget_amount=50000.0,
        ),
        major_limit=1,
        institution_limit=3,
    )
    assert len(limited.recommended_majors) == 1
    assert len(limited.recommended_institutions) == 3
    assert any(len(inst.top_majors) > 1 for inst in limited.recommended_institutions)
