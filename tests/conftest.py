"""Shared offline-safe pytest fixtures for domain, catalog, and integration tests."""

from __future__ import annotations

import pytest

from university_finder.catalog import (
    get_activities,
    get_countries,
    get_institutions,
    get_majors,
    get_subjects,
)
from university_finder.domain import (
    FALLBACK_FX_RATES,
    ActivityId,
    ActivityInfo,
    BudgetPeriod,
    CountryProfile,
    CurrencyCode,
    GradeTrack,
    Institution,
    LifestyleTag,
    MajorProgram,
    QuizSubmission,
    SubjectId,
    SubjectInfo,
    SubjectRating,
)


def make_subject_ratings(
    overrides: dict[SubjectId, tuple[int, int]] | None = None,
    default_k: int = 3,
    default_e: int = 3,
) -> list[SubjectRating]:
    """Build a complete 12-subject rating list in canonical SubjectId order."""
    override_map = overrides or {}
    return [
        SubjectRating(
            subject_id=subject_id,
            knowledge=override_map.get(subject_id, (default_k, default_e))[0],
            enjoyment=override_map.get(subject_id, (default_k, default_e))[1],
        )
        for subject_id in SubjectId
    ]


@pytest.fixture
def all_countries() -> tuple[CountryProfile, ...]:
    return get_countries()


@pytest.fixture
def all_subjects() -> tuple[SubjectInfo, ...]:
    return get_subjects()


@pytest.fixture
def all_activities() -> tuple[ActivityInfo, ...]:
    return get_activities()


@pytest.fixture
def all_majors() -> tuple[MajorProgram, ...]:
    return get_majors()


@pytest.fixture
def all_institutions() -> tuple[Institution, ...]:
    return get_institutions()


@pytest.fixture
def post_9th_institutions() -> tuple[Institution, ...]:
    return get_institutions(grade_track=GradeTrack.POST_9TH)


@pytest.fixture
def post_11th_institutions() -> tuple[Institution, ...]:
    return get_institutions(grade_track=GradeTrack.POST_11TH)


@pytest.fixture
def fallback_fx_rates() -> dict[CurrencyCode, float]:
    return dict(FALLBACK_FX_RATES)


@pytest.fixture
def stem_robotics_9th_profile() -> QuizSubmission:
    return QuizSubmission(
        grade_track=GradeTrack.POST_9TH,
        subject_ratings=make_subject_ratings(
            {
                SubjectId.MATHEMATICS: (5, 5),
                SubjectId.PHYSICS: (5, 5),
                SubjectId.COMPUTER_SCIENCE: (5, 5),
                SubjectId.BIOLOGY: (2, 2),
                SubjectId.HISTORY_SOCIAL: (2, 2),
            }
        ),
        preferred_activities=[ActivityId.ROBOTICS_CODING, ActivityId.RESEARCH_OLYMPIADS],
        budget_amount=18000.0,
        budget_period=BudgetPeriod.ANNUAL,
        currency=CurrencyCode.USD,
        preferred_countries=["JP", "DE", "SG", "PL"],
        preferred_languages=["English"],
        lifestyle_tags=[LifestyleTag.TECH_HUB, LifestyleTag.LOW_TUITION],
    )


@pytest.fixture
def burnout_high_k_low_e_profile() -> QuizSubmission:
    return QuizSubmission(
        grade_track=GradeTrack.POST_11TH,
        subject_ratings=make_subject_ratings(
            {
                SubjectId.MATHEMATICS: (5, 1),
                SubjectId.PHYSICS: (5, 1),
                SubjectId.COMPUTER_SCIENCE: (5, 1),
                SubjectId.ART_DESIGN: (3, 5),
                SubjectId.BIOLOGY: (3, 5),
                SubjectId.LITERATURE_WRITING: (3, 4),
            }
        ),
        preferred_activities=[ActivityId.ART_MEDIA, ActivityId.VOLUNTEERING_COMMUNITY],
        budget_amount=30000.0,
        budget_period=BudgetPeriod.ANNUAL,
        currency=CurrencyCode.USD,
        preferred_countries=[],
        preferred_languages=["English"],
        lifestyle_tags=[],
    )


@pytest.fixture
def bio_global_health_11th_profile() -> QuizSubmission:
    return QuizSubmission(
        grade_track=GradeTrack.POST_11TH,
        subject_ratings=make_subject_ratings(
            {
                SubjectId.BIOLOGY: (5, 5),
                SubjectId.CHEMISTRY: (5, 4),
                SubjectId.MATHEMATICS: (4, 4),
                SubjectId.FOREIGN_LANGUAGES: (4, 5),
            }
        ),
        preferred_activities=[
            ActivityId.VOLUNTEERING_COMMUNITY,
            ActivityId.RESEARCH_OLYMPIADS,
            ActivityId.DEBATE_MUN,
        ],
        budget_amount=40000.0,
        budget_period=BudgetPeriod.ANNUAL,
        currency=CurrencyCode.USD,
        preferred_countries=["GB", "CA", "NL", "AU"],
        preferred_languages=["English"],
        lifestyle_tags=[LifestyleTag.LARGE_METRO, LifestyleTag.ENGLISH_FRIENDLY],
    )


@pytest.fixture
def arts_culinary_low_budget_9th_profile() -> QuizSubmission:
    return QuizSubmission(
        grade_track=GradeTrack.POST_9TH,
        subject_ratings=make_subject_ratings(
            {
                SubjectId.ART_DESIGN: (4, 5),
                SubjectId.FOREIGN_LANGUAGES: (4, 5),
                SubjectId.ECONOMICS_BUSINESS: (3, 4),
                SubjectId.MATHEMATICS: (2, 2),
                SubjectId.PHYSICS: (1, 1),
            }
        ),
        preferred_activities=[ActivityId.ART_MEDIA, ActivityId.MAKER_CULINARY],
        budget_amount=900.0,
        budget_period=BudgetPeriod.MONTHLY,
        currency=CurrencyCode.EUR,
        preferred_countries=["FR", "DE", "NL", "IE", "PL"],
        preferred_languages=["English", "French"],
        lifestyle_tags=[LifestyleTag.LOW_TUITION, LifestyleTag.MILD_CLIMATE],
    )


@pytest.fixture
def exploratory_all_ones_profile() -> QuizSubmission:
    return QuizSubmission(
        grade_track=GradeTrack.POST_9TH,
        subject_ratings=make_subject_ratings(default_k=1, default_e=1),
        preferred_activities=[],
        budget_amount=10000.0,
        budget_period=BudgetPeriod.ANNUAL,
        currency=CurrencyCode.USD,
        preferred_countries=[],
        preferred_languages=[],
        lifestyle_tags=[],
    )


@pytest.fixture
def zero_budget_11th_profile() -> QuizSubmission:
    return QuizSubmission(
        grade_track=GradeTrack.POST_11TH,
        subject_ratings=make_subject_ratings(
            {
                SubjectId.ECONOMICS_BUSINESS: (4, 5),
                SubjectId.MATHEMATICS: (4, 4),
                SubjectId.HISTORY_SOCIAL: (4, 4),
            }
        ),
        preferred_activities=[ActivityId.DEBATE_MUN, ActivityId.ENTREPRENEURSHIP],
        budget_amount=0.0,
        budget_period=BudgetPeriod.ANNUAL,
        currency=CurrencyCode.USD,
        preferred_countries=[],
        preferred_languages=[],
        lifestyle_tags=[LifestyleTag.LOW_TUITION],
    )
