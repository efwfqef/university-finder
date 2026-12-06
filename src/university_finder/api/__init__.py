"""FastAPI REST endpoints for the University Finder."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from university_finder.catalog import (
    get_activities,
    get_countries,
    get_institution,
    get_institutions,
    get_majors,
    get_presets,
    get_subjects,
)
from university_finder.config import get_settings
from university_finder.domain.budget import (
    build_cost_summary,
    get_effective_fx_rates,
    normalize_budget_to_usd,
)
from university_finder.domain.models import (
    ActivityId,
    BudgetPeriod,
    CatalogCounts,
    CountryListResponse,
    CurrencyCode,
    DataFreshness,
    EnrichmentInfo,
    GradeTrack,
    HealthResponse,
    InstitutionDetailResponse,
    InstitutionListItem,
    InstitutionListResponse,
    LifestyleTag,
    ProviderStatuses,
    QuizOptionsResponse,
    QuizSubmission,
    RecommendationResponse,
)
from university_finder.domain.scoring import recommend
from university_finder.services import (
    fetch_country_enrichment,
    fetch_directory_enrichment,
    fetch_fx_rates,
    get_country_freshness,
    get_directory_freshness,
    get_fx_freshness,
)

router = APIRouter(prefix="/api")


def _worst_freshness(*statuses: DataFreshness) -> DataFreshness:
    if DataFreshness.LIVE in statuses:
        return DataFreshness.LIVE
    if DataFreshness.CACHED in statuses:
        return DataFreshness.CACHED
    return DataFreshness.BUILTIN_FALLBACK


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Health check with catalog counts and data freshness."""
    settings = get_settings()
    institutions = list(get_institutions())
    post_9th = sum(1 for i in institutions if i.grade_track == GradeTrack.POST_9TH)
    post_11th = sum(1 for i in institutions if i.grade_track == GradeTrack.POST_11TH)
    fx_freshness = get_fx_freshness()
    dir_freshness = get_directory_freshness()
    country_freshness = get_country_freshness()
    return HealthResponse(
        status="ok",
        data_freshness=fx_freshness,
        providers=ProviderStatuses(
            fx=fx_freshness,
            directory=dir_freshness,
            country=country_freshness,
        ),
        offline_mode=settings.offline_mode,
        catalog_counts=CatalogCounts(
            countries=len(list(get_countries())),
            institutions=len(institutions),
            post_9th_institutions=post_9th,
            post_11th_institutions=post_11th,
            majors=len(list(get_majors())),
        ),
    )


@router.get("/quiz/options", response_model=QuizOptionsResponse)
async def quiz_options() -> QuizOptionsResponse:
    """Return all quiz options: subjects, activities, countries, presets, and FX rates."""
    fx_rates, freshness = await fetch_fx_rates()
    countries = list(get_countries())
    all_languages: set[str] = set()
    for country in countries:
        all_languages.update(country.instruction_languages)
    for inst in get_institutions():
        all_languages.update(inst.instruction_languages)
    return QuizOptionsResponse(
        grade_tracks=list(GradeTrack),
        subjects=list(get_subjects()),
        activities=list(get_activities()),
        currencies=list(CurrencyCode),
        countries=countries,
        lifestyle_tags=list(LifestyleTag),
        languages=sorted(all_languages),
        presets=list(get_presets()),
        fx_rates=fx_rates,
        data_freshness=freshness,
    )


@router.post("/recommendations", response_model=RecommendationResponse)
@router.post("/quiz/recommend", response_model=RecommendationResponse)
async def quiz_recommend(submission: QuizSubmission) -> RecommendationResponse:
    """Process a quiz submission and return personalized recommendations."""
    fx_rates, freshness = await fetch_fx_rates()
    return recommend(
        submission,
        fx_rates=fx_rates,
        data_freshness=freshness,
    )


@router.get("/countries", response_model=CountryListResponse)
async def list_countries() -> CountryListResponse:
    """List all countries in the catalog."""
    _, freshness = await fetch_fx_rates()
    countries = list(get_countries())
    return CountryListResponse(
        total=len(countries),
        data_freshness=freshness,
        items=countries,
    )


@router.get("/institutions", response_model=InstitutionListResponse)
async def list_institutions(
    grade_track: GradeTrack | None = None,
    country: str | None = None,
    currency: CurrencyCode = CurrencyCode.USD,
    budget: float | None = Query(default=None, ge=0),
    max_budget: float | None = Query(default=None, ge=0),
    budget_period: BudgetPeriod = BudgetPeriod.ANNUAL,
    major_id: str | None = None,
    activity: ActivityId | None = None,
    language: str | None = None,
    lifestyle: LifestyleTag | None = None,
    q: str | None = None,
) -> InstitutionListResponse:
    """List institutions with optional filtering across track, country, budget, and tags."""
    fx_rates, freshness = await fetch_fx_rates()
    effective_fx = get_effective_fx_rates(fx_rates)
    institutions = list(get_institutions())
    countries_map = {c.cca2.casefold(): c for c in get_countries()}
    majors_map = {m.id: m for m in get_majors()}

    clean_country = country.strip().casefold() if country and country.strip() else None
    clean_major_id = major_id.strip() if major_id and major_id.strip() else None
    clean_language = language.strip().casefold() if language and language.strip() else None
    clean_query = q.strip().casefold() if q and q.strip() else None

    effective_budget_input = max_budget if max_budget is not None else budget
    budget_usd = None
    if effective_budget_input is not None:
        budget_usd = normalize_budget_to_usd(
            effective_budget_input, budget_period, currency, effective_fx
        )

    max_annual_display: float | None = None
    if max_budget is not None:
        max_annual_display = (
            max_budget * 12.0 if budget_period == BudgetPeriod.MONTHLY else max_budget
        )

    items: list[InstitutionListItem] = []
    for inst in institutions:
        if grade_track is not None and inst.grade_track != grade_track:
            continue
        if clean_country is not None and inst.country_code.casefold() != clean_country:
            continue
        if clean_major_id is not None and clean_major_id not in inst.offered_major_ids:
            continue
        if activity is not None and activity not in inst.campus_activities:
            continue
        if clean_language is not None and not any(
            clean_language == lang.casefold() or clean_language in lang.casefold()
            for lang in inst.instruction_languages
        ):
            continue
        if lifestyle is not None and lifestyle not in inst.lifestyle_tags:
            continue

        country_profile = countries_map.get(inst.country_code.casefold())
        if country_profile is None:
            continue

        matching_majors = [majors_map[mid] for mid in inst.offered_major_ids if mid in majors_map]

        if clean_query is not None:
            searchable_parts = [
                inst.id,
                inst.name,
                inst.city,
                inst.country_code,
                inst.pathway_type,
                inst.credential,
                inst.summary,
                country_profile.name,
                country_profile.region,
                *(m.name for m in matching_majors),
                *(m.id for m in matching_majors),
            ]
            searchable_blob = " ".join(searchable_parts).casefold()
            if clean_query not in searchable_blob:
                continue

        cost_summary = build_cost_summary(
            inst.annual_cost_usd,
            user_annual_budget_usd=budget_usd,
            display_currency=currency,
            fx_rates=effective_fx,
            scholarship_note=inst.scholarship_note,
            part_time_work_note=inst.part_time_work_note,
        )

        if (
            max_annual_display is not None
            and cost_summary.display.annual_total > max_annual_display + 1e-6
        ):
            continue

        items.append(
            InstitutionListItem(
                institution=inst,
                country=country_profile,
                cost_summary=cost_summary,
                matching_majors=matching_majors,
            )
        )

    return InstitutionListResponse(
        total=len(items),
        currency=currency,
        data_freshness=freshness,
        items=items,
    )


@router.get("/institutions/{institution_id}", response_model=InstitutionDetailResponse)
async def get_institution_detail(
    institution_id: str,
    currency: CurrencyCode = CurrencyCode.USD,
    budget_amount: float | None = Query(default=None, ge=0),
    budget: float | None = Query(default=None, ge=0),
    budget_period: BudgetPeriod = BudgetPeriod.ANNUAL,
) -> InstitutionDetailResponse:
    """Get detailed information about a specific institution."""
    inst = get_institution(institution_id)
    if inst is None:
        raise HTTPException(status_code=404, detail=f"Institution '{institution_id}' not found")

    fx_rates, fx_freshness = await fetch_fx_rates()
    effective_fx = get_effective_fx_rates(fx_rates)
    countries_map = {c.cca2.casefold(): c for c in get_countries()}
    country_profile = countries_map.get(inst.country_code.casefold())
    if country_profile is None:
        raise HTTPException(status_code=404, detail=f"Country '{inst.country_code}' not found")

    majors_map = {m.id: m for m in get_majors()}
    inst_majors = [majors_map[mid] for mid in inst.offered_major_ids if mid in majors_map]

    effective_budget = budget_amount if budget_amount is not None else budget
    budget_usd = None
    if effective_budget is not None:
        budget_usd = normalize_budget_to_usd(
            effective_budget, budget_period, currency, effective_fx
        )

    cost_summary = build_cost_summary(
        inst.annual_cost_usd,
        user_annual_budget_usd=budget_usd,
        display_currency=currency,
        fx_rates=effective_fx,
        scholarship_note=inst.scholarship_note,
        part_time_work_note=inst.part_time_work_note,
    )

    domains, web_pages, dir_freshness = await fetch_directory_enrichment(
        inst.name, country_profile.name
    )
    income_level, wb_region, country_freshness = await fetch_country_enrichment(
        country_profile.worldbank_iso3
    )
    if income_level is not None or wb_region is not None:
        country_profile = country_profile.model_copy(
            update={
                "worldbank_income_level": income_level,
                "worldbank_region": wb_region,
            }
        )

    enrichment_freshness = _worst_freshness(fx_freshness, dir_freshness, country_freshness)

    return InstitutionDetailResponse(
        institution=inst,
        country=country_profile,
        majors=inst_majors,
        cost_summary=cost_summary,
        enrichment=EnrichmentInfo(
            official_domains=domains,
            official_web_pages=web_pages,
            worldbank_income_level=income_level,
            data_freshness=enrichment_freshness,
        ),
    )
