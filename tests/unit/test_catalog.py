"""Unit tests for curated built-in catalog completeness, integrity, and presets."""

from __future__ import annotations

import pytest

from university_finder.catalog import (
    ACTIVITIES,
    ACTIVITY_MAP,
    COUNTRIES,
    COUNTRY_MAP,
    INSTITUTIONS,
    MAJOR_MAP,
    MAJORS,
    PRESETS,
    SUBJECTS,
    get_activities,
    get_activity,
    get_countries,
    get_country,
    get_institution,
    get_institutions,
    get_major,
    get_majors,
    get_preset,
    get_presets,
    get_subject,
    get_subjects,
)
from university_finder.domain import (
    ActivityId,
    CurrencyCode,
    GradeTrack,
    QuizSubmission,
    SubjectId,
)

pytestmark = pytest.mark.unit

EXPECTED_COUNTRY_CODES = {
    "US",
    "GB",
    "DE",
    "CA",
    "JP",
    "NL",
    "AU",
    "SG",
    "KR",
    "FR",
    "CH",
    "IE",
    "CZ",
    "PL",
}


def test_exact_countries_and_required_fields() -> None:
    assert len(COUNTRIES) == 14
    assert {c.cca2 for c in COUNTRIES} == EXPECTED_COUNTRY_CODES
    assert len({c.cca3 for c in COUNTRIES}) == 14
    assert len({c.worldbank_iso3 for c in COUNTRIES}) == 14

    for country in COUNTRIES:
        assert len(country.cca2) == 2
        assert len(country.cca3) == 3
        assert len(country.worldbank_iso3) == 3
        assert country.name
        assert country.capital
        assert country.region
        assert country.languages
        assert country.instruction_languages
        assert country.climate_tags
        assert country.lifestyle_tags
        assert country.visa_summary
        assert country.post_9th_minor_rules
        assert country.work_rights
        assert country.healthcare_norms
        assert country.housing_norms
        assert country.safety_and_culture


def test_exact_subjects_and_activities() -> None:
    assert len(SUBJECTS) == 12
    assert {s.id for s in SUBJECTS} == set(SubjectId)
    for subject in SUBJECTS:
        assert subject.name
        assert subject.category
        assert subject.description
        assert subject.typical_careers

    assert len(ACTIVITIES) == 12
    assert {a.id for a in ACTIVITIES} == set(ActivityId)
    for activity in ACTIVITIES:
        assert activity.name
        assert activity.description
        assert activity.related_subjects
        assert activity.related_skills


def test_majors_completeness_and_integrity() -> None:
    assert len(MAJORS) >= 18
    assert len({m.id for m in MAJORS}) == len(MAJORS)

    post_9th_offered: set[str] = set()
    post_11th_offered: set[str] = set()
    for inst in INSTITUTIONS:
        if inst.grade_track == GradeTrack.POST_9TH:
            post_9th_offered.update(inst.offered_major_ids)
        else:
            post_11th_offered.update(inst.offered_major_ids)

    for major in MAJORS:
        assert major.name
        assert major.field_cluster
        assert major.description
        assert major.subject_weights
        for subj_id, weight in major.subject_weights.items():
            assert subj_id in SubjectId
            assert 0.0 < weight <= 1.0
        for act_id in major.activity_affinities:
            assert act_id in ActivityId
        assert major.career_outcomes
        assert major.grade_tracks
        assert major.typical_study_focus
        assert major.id in post_9th_offered, f"{major.id} missing from post-9th institutions"
        assert major.id in post_11th_offered, f"{major.id} missing from post-11th institutions"


def test_institutions_counts_and_dual_track_distribution() -> None:
    assert len(INSTITUTIONS) >= 28
    post_9th = [i for i in INSTITUTIONS if i.grade_track == GradeTrack.POST_9TH]
    post_11th = [i for i in INSTITUTIONS if i.grade_track == GradeTrack.POST_11TH]
    assert len(post_9th) >= 12
    assert len(post_11th) >= 16
    assert len({i.id for i in INSTITUTIONS}) == len(INSTITUTIONS)

    for inst in INSTITUTIONS:
        assert inst.duration_years > 0
        assert inst.official_url.startswith(("https://", "http://"))
        assert inst.summary


def test_every_country_covered_in_both_tracks() -> None:
    for cca2 in EXPECTED_COUNTRY_CODES:
        post_9th = get_institutions(grade_track=GradeTrack.POST_9TH, country_code=cca2)
        post_11th = get_institutions(grade_track=GradeTrack.POST_11TH, country_code=cca2)
        assert len(post_9th) >= 1, f"Missing post-9th institution for {cca2}"
        assert len(post_11th) >= 1, f"Missing post-11th institution for {cca2}"


def test_institution_referential_integrity() -> None:
    for inst in INSTITUTIONS:
        assert inst.country_code in COUNTRY_MAP
        assert inst.offered_major_ids
        for major_id in inst.offered_major_ids:
            assert major_id in MAJOR_MAP
            assert inst.grade_track in MAJOR_MAP[major_id].grade_tracks
        assert inst.campus_activities
        for act_id in inst.campus_activities:
            assert act_id in ACTIVITY_MAP
        assert inst.instruction_languages
        assert inst.lifestyle_tags


def test_schedule_details_complete_and_track_specific() -> None:
    post_9th_keywords = ("guardian", "custodian", "consent", "parent", "sponsor", "minor")
    post_11th_keywords = (
        "11-year",
        "12-year",
        "foundation",
        "studienkolleg",
        "bridge",
        "direct entry",
        "direct-entry",
    )

    for inst in INSTITUTIONS:
        how = inst.schedule.how_it_works
        req = inst.schedule.what_is_required
        when = inst.schedule.when_it_takes_place

        assert how.admissions_process
        assert how.credit_and_study_system
        assert how.attendance_and_grading

        assert req.academic_prerequisites
        assert req.standardized_exams
        assert req.language_requirement
        assert req.portfolio_or_interview
        assert req.age_and_guardian_rule

        assert when.academic_calendar
        assert when.typical_class_hours
        assert when.visa_lead_time
        assert len(when.daily_schedule) >= 4
        assert len(when.admissions_timeline) >= 4
        for block in when.daily_schedule:
            assert block.time_window
            assert block.activity
        for milestone in when.admissions_timeline:
            assert milestone.window
            assert milestone.milestone

        rule_lower = req.age_and_guardian_rule.lower()
        if inst.grade_track == GradeTrack.POST_9TH:
            assert any(kw in rule_lower for kw in post_9th_keywords), (
                f"{inst.id} missing post-9th minor/guardian detail"
            )
        else:
            assert any(kw in rule_lower for kw in post_11th_keywords), (
                f"{inst.id} missing post-11th bridge/entry detail"
            )


def test_five_category_cost_invariants_on_catalog() -> None:
    for inst in INSTITUTIONS:
        cost = inst.annual_cost_usd
        assert cost.currency == CurrencyCode.USD
        assert cost.tuition_fees >= 0.0
        assert cost.travel_commute > 0.0
        assert cost.food > 0.0
        assert cost.entertainment > 0.0
        assert cost.activities > 0.0
        expected_annual = round(
            cost.tuition_fees
            + cost.travel_commute
            + cost.food
            + cost.entertainment
            + cost.activities,
            2,
        )
        assert cost.annual_total == expected_annual
        assert cost.monthly_total == round(expected_annual / 12.0, 2)


def test_quiz_presets_valid() -> None:
    assert len(PRESETS) >= 2
    preset_ids = {p.id for p in PRESETS}
    assert "preset-9th" in preset_ids
    assert "preset-11th" in preset_ids

    preset_9th = get_preset("preset-9th")
    preset_11th = get_preset("preset-11th")
    assert preset_9th is not None
    assert preset_9th.submission.grade_track == GradeTrack.POST_9TH
    assert preset_11th is not None
    assert preset_11th.submission.grade_track == GradeTrack.POST_11TH

    for preset in PRESETS:
        assert preset.label
        assert preset.description
        validated = QuizSubmission.model_validate(preset.submission.model_dump())
        assert len(validated.subject_ratings) == 12
        assert len({r.subject_id for r in validated.subject_ratings}) == 12
        for cca2 in validated.preferred_countries:
            assert cca2 in COUNTRY_MAP


def test_catalog_accessors_and_lookup_maps() -> None:
    assert len(get_countries()) == 14
    assert len(get_subjects()) == 12
    assert len(get_activities()) == 12
    assert len(get_majors()) == len(MAJORS)
    assert len(get_institutions()) == len(INSTITUTIONS)
    assert len(get_presets()) == len(PRESETS)

    jp_9th = get_institutions(grade_track=GradeTrack.POST_9TH, country_code="jp")
    assert len(jp_9th) == 1
    assert jp_9th[0].id == "inst-jp-tokyo-kosen"

    assert get_country("us") is not None
    assert get_country("XX") is None
    assert get_subject(SubjectId.MATHEMATICS) is not None
    assert get_activity(ActivityId.ROBOTICS_CODING) is not None
    assert get_major("software_engineering_ai") is not None
    assert get_major("missing") is None
    assert get_institution("inst-us-purdue") is not None
    assert get_institution("missing") is None
    assert get_preset("missing") is None
