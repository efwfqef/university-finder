"""Canonical Pydantic v2 domain schemas and validation invariants."""

from __future__ import annotations

import math
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, Field, field_validator, model_validator


class GradeTrack(StrEnum):
    POST_9TH = "post-9th"
    POST_11TH = "post-11th"


class CurrencyCode(StrEnum):
    USD = "USD"
    EUR = "EUR"
    GBP = "GBP"
    CAD = "CAD"
    AUD = "AUD"
    JPY = "JPY"
    SGD = "SGD"
    KRW = "KRW"
    CHF = "CHF"
    CZK = "CZK"
    PLN = "PLN"


class SubjectId(StrEnum):
    MATHEMATICS = "mathematics"
    PHYSICS = "physics"
    CHEMISTRY = "chemistry"
    BIOLOGY = "biology"
    COMPUTER_SCIENCE = "computer_science"
    LITERATURE_WRITING = "literature_writing"
    HISTORY_SOCIAL = "history_social"
    ECONOMICS_BUSINESS = "economics_business"
    ART_DESIGN = "art_design"
    FOREIGN_LANGUAGES = "foreign_languages"
    GEOGRAPHY_EARTH = "geography_earth"
    PE_SPORTS = "pe_sports"


class ActivityId(StrEnum):
    ROBOTICS_CODING = "robotics_coding"
    SPORTS_ATHLETICS = "sports_athletics"
    DEBATE_MUN = "debate_mun"
    MUSIC_THEATER = "music_theater"
    VOLUNTEERING_COMMUNITY = "volunteering_community"
    ENTREPRENEURSHIP = "entrepreneurship"
    ART_MEDIA = "art_media"
    RESEARCH_OLYMPIADS = "research_olympiads"
    OUTDOOR_TRAVEL = "outdoor_travel"
    GAMING_ESPORTS = "gaming_esports"
    STUDENT_LEADERSHIP = "student_leadership"
    MAKER_CULINARY = "maker_culinary"


class LifestyleTag(StrEnum):
    LARGE_METRO = "large-metro"
    CAMPUS_TOWN = "campus-town"
    MILD_CLIMATE = "mild-climate"
    FOUR_SEASONS = "four-seasons"
    ENGLISH_FRIENDLY = "english-friendly"
    PART_TIME_WORK_FRIENDLY = "part-time-work-friendly"
    LOW_TUITION = "low-tuition"
    TECH_HUB = "tech-hub"


class BudgetFit(StrEnum):
    WITHIN_BUDGET = "within_budget"
    STRETCH = "stretch"
    OVER_BUDGET = "over_budget"


class DataFreshness(StrEnum):
    LIVE = "live"
    CACHED = "cached"
    BUILTIN_FALLBACK = "builtin_fallback"


class BudgetPeriod(StrEnum):
    ANNUAL = "annual"
    MONTHLY = "monthly"


class SubjectQuadrant(StrEnum):
    CORE_FIT = "core_fit"
    GROWTH_PASSION = "growth_passion"
    CAPABLE_LOW_JOY = "capable_low_joy"
    EXPLORATORY = "exploratory"


def _ensure_finite(value: float) -> float:
    if not math.isfinite(value):
        raise ValueError("Value must be a finite number")
    return value


class SubjectRating(BaseModel):
    subject_id: SubjectId
    knowledge: Annotated[int, Field(ge=1, le=5)]
    enjoyment: Annotated[int, Field(ge=1, le=5)]


class SubjectInfo(BaseModel):
    id: SubjectId
    name: Annotated[str, Field(min_length=1)]
    category: Annotated[str, Field(min_length=1)]
    description: Annotated[str, Field(min_length=1)]
    typical_careers: Annotated[list[str], Field(min_length=1)]


class ActivityInfo(BaseModel):
    id: ActivityId
    name: Annotated[str, Field(min_length=1)]
    description: Annotated[str, Field(min_length=1)]
    related_subjects: Annotated[list[SubjectId], Field(min_length=1)]
    related_skills: Annotated[list[str], Field(min_length=1)]


class DailyScheduleBlock(BaseModel):
    time_window: Annotated[str, Field(min_length=1)]
    activity: Annotated[str, Field(min_length=1)]


class AdmissionsMilestone(BaseModel):
    window: Annotated[str, Field(min_length=1)]
    milestone: Annotated[str, Field(min_length=1)]


class ScheduleHowItWorks(BaseModel):
    admissions_process: Annotated[str, Field(min_length=1)]
    credit_and_study_system: Annotated[str, Field(min_length=1)]
    attendance_and_grading: Annotated[str, Field(min_length=1)]


class ScheduleWhatIsRequired(BaseModel):
    academic_prerequisites: Annotated[str, Field(min_length=1)]
    standardized_exams: Annotated[str, Field(min_length=1)]
    language_requirement: Annotated[str, Field(min_length=1)]
    portfolio_or_interview: Annotated[str, Field(min_length=1)]
    age_and_guardian_rule: Annotated[str, Field(min_length=1)]


class ScheduleWhenItTakesPlace(BaseModel):
    academic_calendar: Annotated[str, Field(min_length=1)]
    typical_class_hours: Annotated[str, Field(min_length=1)]
    daily_schedule: Annotated[list[DailyScheduleBlock], Field(min_length=1)]
    admissions_timeline: Annotated[list[AdmissionsMilestone], Field(min_length=1)]
    visa_lead_time: Annotated[str, Field(min_length=1)]


class ScheduleDetails(BaseModel):
    how_it_works: ScheduleHowItWorks
    what_is_required: ScheduleWhatIsRequired
    when_it_takes_place: ScheduleWhenItTakesPlace


class CostBreakdown5(BaseModel):
    tuition_fees: Annotated[float, Field(ge=0)]
    travel_commute: Annotated[float, Field(ge=0)]
    food: Annotated[float, Field(ge=0)]
    entertainment: Annotated[float, Field(ge=0)]
    activities: Annotated[float, Field(ge=0)]
    annual_total: Annotated[float, Field(ge=0)]
    monthly_total: Annotated[float, Field(ge=0)]
    currency: CurrencyCode

    @field_validator(
        "tuition_fees",
        "travel_commute",
        "food",
        "entertainment",
        "activities",
        "annual_total",
        "monthly_total",
    )
    @classmethod
    def _validate_finite(cls, value: float) -> float:
        return _ensure_finite(value)

    @model_validator(mode="after")
    def _validate_totals_invariant(self) -> CostBreakdown5:
        expected_annual = round(
            self.tuition_fees
            + self.travel_commute
            + self.food
            + self.entertainment
            + self.activities,
            2,
        )
        if abs(self.annual_total - expected_annual) > 1e-6:
            raise ValueError(
                f"annual_total ({self.annual_total}) must equal sum of 5 categories "
                f"({expected_annual})"
            )
        expected_monthly = round(self.annual_total / 12.0, 2)
        if abs(self.monthly_total - expected_monthly) > 1e-6:
            raise ValueError(
                f"monthly_total ({self.monthly_total}) must equal round(annual_total / 12, 2) "
                f"({expected_monthly})"
            )
        return self


class CostSummary(BaseModel):
    annual_usd: CostBreakdown5
    display: CostBreakdown5
    budget_fit: BudgetFit
    budget_delta_display: float
    scholarship_note: str
    part_time_work_note: str

    @field_validator("annual_usd")
    @classmethod
    def _validate_usd_base(cls, value: CostBreakdown5) -> CostBreakdown5:
        if value.currency != CurrencyCode.USD:
            raise ValueError("annual_usd must be denominated in USD")
        return value

    @field_validator("budget_delta_display")
    @classmethod
    def _validate_delta_finite(cls, value: float) -> float:
        return _ensure_finite(value)


class CountryProfile(BaseModel):
    cca2: Annotated[str, Field(min_length=2, max_length=2)]
    cca3: Annotated[str, Field(min_length=3, max_length=3)]
    worldbank_iso3: Annotated[str, Field(min_length=3, max_length=3)]
    name: Annotated[str, Field(min_length=1)]
    region: Annotated[str, Field(min_length=1)]
    capital: Annotated[str, Field(min_length=1)]
    currency: CurrencyCode
    languages: Annotated[list[str], Field(min_length=1)]
    instruction_languages: Annotated[list[str], Field(min_length=1)]
    climate_tags: Annotated[list[str], Field(min_length=1)]
    lifestyle_tags: Annotated[list[LifestyleTag], Field(min_length=1)]
    visa_summary: Annotated[str, Field(min_length=1)]
    post_9th_minor_rules: Annotated[str, Field(min_length=1)]
    work_rights: Annotated[str, Field(min_length=1)]
    healthcare_norms: Annotated[str, Field(min_length=1)]
    housing_norms: Annotated[str, Field(min_length=1)]
    safety_and_culture: Annotated[str, Field(min_length=1)]
    worldbank_income_level: str | None = None
    worldbank_region: str | None = None


class MajorProgram(BaseModel):
    id: Annotated[str, Field(min_length=1)]
    name: Annotated[str, Field(min_length=1)]
    field_cluster: Annotated[str, Field(min_length=1)]
    description: Annotated[str, Field(min_length=1)]
    grade_tracks: Annotated[list[GradeTrack], Field(min_length=1)]
    subject_weights: Annotated[dict[SubjectId, float], Field(min_length=1)]
    activity_affinities: list[ActivityId]
    career_outcomes: Annotated[list[str], Field(min_length=1)]
    typical_study_focus: str = ""

    @field_validator("subject_weights")
    @classmethod
    def _validate_subject_weights(
        cls, value: dict[SubjectId, float]
    ) -> dict[SubjectId, float]:
        for subject_id, weight in value.items():
            if not math.isfinite(weight) or weight <= 0.0 or weight > 1.0:
                raise ValueError(
                    f"Subject weight for {subject_id} must be in (0.0, 1.0], got {weight}"
                )
        return value


class Institution(BaseModel):
    id: Annotated[str, Field(min_length=1)]
    name: Annotated[str, Field(min_length=1)]
    country_code: Annotated[str, Field(min_length=2, max_length=2)]
    city: Annotated[str, Field(min_length=1)]
    grade_track: GradeTrack
    pathway_type: Annotated[str, Field(min_length=1)]
    credential: Annotated[str, Field(min_length=1)]
    duration_years: Annotated[float, Field(gt=0)]
    instruction_languages: Annotated[list[str], Field(min_length=1)]
    offered_major_ids: Annotated[list[str], Field(min_length=1)]
    campus_activities: Annotated[list[ActivityId], Field(min_length=1)]
    lifestyle_tags: Annotated[list[LifestyleTag], Field(min_length=1)]
    annual_cost_usd: CostBreakdown5
    schedule: ScheduleDetails
    scholarship_note: Annotated[str, Field(min_length=1)]
    part_time_work_note: Annotated[str, Field(min_length=1)]
    official_url: Annotated[str, Field(min_length=1)]
    summary: Annotated[str, Field(min_length=1)]

    @field_validator("duration_years")
    @classmethod
    def _validate_duration_finite(cls, value: float) -> float:
        return _ensure_finite(value)

    @field_validator("annual_cost_usd")
    @classmethod
    def _validate_institution_usd(cls, value: CostBreakdown5) -> CostBreakdown5:
        if value.currency != CurrencyCode.USD:
            raise ValueError("Institution annual_cost_usd must be denominated in USD")
        return value


class QuizSubmission(BaseModel):
    grade_track: GradeTrack
    subject_ratings: list[SubjectRating] = Field(default_factory=list)
    preferred_activities: list[ActivityId] = Field(default_factory=list)
    budget_amount: Annotated[float, Field(ge=0, le=1_000_000_000)]
    budget_period: BudgetPeriod = BudgetPeriod.ANNUAL
    currency: CurrencyCode = CurrencyCode.USD
    preferred_countries: list[str] = Field(default_factory=list)
    preferred_languages: list[str] = Field(default_factory=list)
    lifestyle_tags: list[LifestyleTag] = Field(default_factory=list)
    strict_country_filter: bool = False
    max_budget_filter_only: bool = False

    @field_validator("budget_amount")
    @classmethod
    def _validate_budget_finite(cls, value: float) -> float:
        return _ensure_finite(value)

    @field_validator("subject_ratings")
    @classmethod
    def _validate_unique_subjects(
        cls, value: list[SubjectRating]
    ) -> list[SubjectRating]:
        seen: set[SubjectId] = set()
        for rating in value:
            if rating.subject_id in seen:
                raise ValueError(f"Duplicate subject rating for {rating.subject_id}")
            seen.add(rating.subject_id)
        return value


class QuizPreset(BaseModel):
    id: Annotated[str, Field(min_length=1)]
    label: Annotated[str, Field(min_length=1)]
    description: Annotated[str, Field(min_length=1)]
    submission: QuizSubmission


class QuadrantSubjectSummary(BaseModel):
    subject_id: SubjectId
    subject_name: str
    knowledge: int
    enjoyment: int
    quadrant: SubjectQuadrant


class ProfileSummary(BaseModel):
    dominant_quadrant_subjects: list[QuadrantSubjectSummary]
    career_clusters: list[str]


class MajorMatch(BaseModel):
    major: MajorProgram
    score: Annotated[float, Field(ge=0, le=100)]
    match_reasons: list[str]
    caution_notes: list[str]


class InstitutionMatch(BaseModel):
    institution: Institution
    country: CountryProfile
    score: Annotated[float, Field(ge=0, le=100)]
    match_reasons: list[str]
    caution_notes: list[str]
    top_majors: list[MajorMatch]
    cost_summary: CostSummary


class RecommendationResponse(BaseModel):
    normalized_annual_budget_usd: float
    display_currency: CurrencyCode
    fx_rates: dict[str, float]
    data_freshness: DataFreshness
    profile_summary: ProfileSummary
    recommended_majors: list[MajorMatch]
    recommended_institutions: list[InstitutionMatch]


class InstitutionListItem(BaseModel):
    institution: Institution
    country: CountryProfile
    cost_summary: CostSummary
    matching_majors: list[MajorProgram]


class InstitutionListResponse(BaseModel):
    total: int
    currency: CurrencyCode
    data_freshness: DataFreshness
    items: list[InstitutionListItem]


class EnrichmentInfo(BaseModel):
    official_domains: list[str] = Field(default_factory=list)
    official_web_pages: list[str] = Field(default_factory=list)
    worldbank_income_level: str | None = None
    data_freshness: DataFreshness


class InstitutionDetailResponse(BaseModel):
    institution: Institution
    country: CountryProfile
    majors: list[MajorProgram]
    cost_summary: CostSummary
    enrichment: EnrichmentInfo


class CountryListResponse(BaseModel):
    total: int
    data_freshness: DataFreshness
    items: list[CountryProfile]


class ProviderStatuses(BaseModel):
    fx: DataFreshness
    directory: DataFreshness
    country: DataFreshness


class CatalogCounts(BaseModel):
    countries: int
    institutions: int
    post_9th_institutions: int
    post_11th_institutions: int
    majors: int


class HealthResponse(BaseModel):
    status: str = "ok"
    data_freshness: DataFreshness
    providers: ProviderStatuses
    offline_mode: bool
    catalog_counts: CatalogCounts


class QuizOptionsResponse(BaseModel):
    grade_tracks: list[GradeTrack]
    subjects: list[SubjectInfo]
    activities: list[ActivityInfo]
    currencies: list[CurrencyCode]
    countries: list[CountryProfile]
    lifestyle_tags: list[LifestyleTag]
    languages: list[str]
    presets: list[QuizPreset]
    fx_rates: dict[str, float]
    data_freshness: DataFreshness
