"""Unit tests for 5-category cost accounting, FX conversion, and budget-fit math."""

from __future__ import annotations

import math

import pytest
from pydantic import ValidationError

from university_finder.domain import (
    FALLBACK_FX_RATES,
    BudgetFit,
    BudgetPeriod,
    CostBreakdown5,
    CurrencyCode,
    build_cost_breakdown,
    build_cost_summary,
    classify_budget_fit,
    convert_cost_breakdown,
    convert_from_usd,
    convert_to_usd,
    get_effective_fx_rates,
    get_fx_rate,
    normalize_budget_to_usd,
)

pytestmark = pytest.mark.unit


def test_fallback_fx_rates_complete() -> None:
    assert len(FALLBACK_FX_RATES) == 11
    for currency in CurrencyCode:
        assert currency in FALLBACK_FX_RATES
        rate = FALLBACK_FX_RATES[currency]
        assert math.isfinite(rate)
        assert rate > 0.0
    assert FALLBACK_FX_RATES[CurrencyCode.USD] == 1.0

    effective = get_effective_fx_rates()
    assert set(effective.keys()) == {c.value for c in CurrencyCode}


def test_fx_rate_fallback_on_missing_or_bad_override() -> None:
    expected_eur = FALLBACK_FX_RATES[CurrencyCode.EUR]
    assert get_fx_rate(CurrencyCode.EUR, {"EUR": -1.0}) == expected_eur
    assert get_fx_rate(CurrencyCode.EUR, {"EUR": 0.0}) == expected_eur
    assert get_fx_rate(CurrencyCode.EUR, {"EUR": math.nan}) == expected_eur
    assert get_fx_rate(CurrencyCode.EUR, {"EUR": math.inf}) == expected_eur
    assert get_fx_rate(CurrencyCode.EUR, {}) == expected_eur
    assert get_fx_rate(CurrencyCode.EUR, {"EUR": 0.95}) == 0.95
    assert get_fx_rate(CurrencyCode.USD, {"USD": 2.0}) == 1.0


def test_build_cost_breakdown_invariants() -> None:
    breakdown = build_cost_breakdown(
        tuition_fees=12345.678,
        travel_commute=987.654,
        food=4321.123,
        entertainment=1111.111,
        activities=555.556,
    )
    assert breakdown.currency == CurrencyCode.USD
    assert breakdown.tuition_fees == 12345.68
    assert breakdown.travel_commute == 987.65
    assert breakdown.food == 4321.12
    assert breakdown.entertainment == 1111.11
    assert breakdown.activities == 555.56
    expected_annual = round(12345.68 + 987.65 + 4321.12 + 1111.11 + 555.56, 2)
    assert breakdown.annual_total == expected_annual
    assert breakdown.monthly_total == round(expected_annual / 12.0, 2)


def test_cost_breakdown5_rejects_broken_invariant() -> None:
    with pytest.raises(ValidationError):
        CostBreakdown5(
            tuition_fees=1000.0,
            travel_commute=100.0,
            food=200.0,
            entertainment=50.0,
            activities=50.0,
            annual_total=9999.0,
            monthly_total=round(1400.0 / 12.0, 2),
            currency=CurrencyCode.USD,
        )

    with pytest.raises(ValidationError):
        CostBreakdown5(
            tuition_fees=1000.0,
            travel_commute=100.0,
            food=200.0,
            entertainment=50.0,
            activities=50.0,
            annual_total=1400.0,
            monthly_total=999.0,
            currency=CurrencyCode.USD,
        )

    with pytest.raises(ValidationError):
        CostBreakdown5(
            tuition_fees=-1.0,
            travel_commute=0.0,
            food=0.0,
            entertainment=0.0,
            activities=0.0,
            annual_total=-1.0,
            monthly_total=-0.08,
            currency=CurrencyCode.USD,
        )

    with pytest.raises(ValidationError):
        CostBreakdown5(
            tuition_fees=math.nan,
            travel_commute=0.0,
            food=0.0,
            entertainment=0.0,
            activities=0.0,
            annual_total=0.0,
            monthly_total=0.0,
            currency=CurrencyCode.USD,
        )


@pytest.mark.parametrize("target_currency", list(CurrencyCode))
def test_convert_cost_breakdown_all_11_currencies(target_currency: CurrencyCode) -> None:
    usd_cost = build_cost_breakdown(
        tuition_fees=14321.17,
        travel_commute=1123.45,
        food=3890.51,
        entertainment=1412.33,
        activities=678.99,
    )
    converted = convert_cost_breakdown(usd_cost, target_currency)
    assert converted.currency == target_currency
    sum_categories = round(
        converted.tuition_fees
        + converted.travel_commute
        + converted.food
        + converted.entertainment
        + converted.activities,
        2,
    )
    assert converted.annual_total == sum_categories
    assert converted.monthly_total == round(converted.annual_total / 12.0, 2)


def test_normalize_budget_annual_vs_monthly() -> None:
    monthly_eur = normalize_budget_to_usd(1000.0, BudgetPeriod.MONTHLY, CurrencyCode.EUR)
    annual_eur = normalize_budget_to_usd(12000.0, BudgetPeriod.ANNUAL, CurrencyCode.EUR)
    assert monthly_eur == annual_eur

    monthly_jpy = normalize_budget_to_usd(150000.0, BudgetPeriod.MONTHLY, CurrencyCode.JPY)
    annual_jpy = normalize_budget_to_usd(1800000.0, BudgetPeriod.ANNUAL, CurrencyCode.JPY)
    assert monthly_jpy == annual_jpy
    assert monthly_jpy > 0.0


@pytest.mark.parametrize("currency", list(CurrencyCode))
def test_currency_round_trip_bounds(currency: CurrencyCode) -> None:
    original_usd = 12345.67
    foreign = convert_from_usd(original_usd, currency)
    round_trip = convert_to_usd(foreign, currency)
    if currency == CurrencyCode.USD:
        assert round_trip == original_usd
    else:
        assert abs(round_trip - original_usd) <= 0.02


def test_zero_budget_edge_cases() -> None:
    assert classify_budget_fit(0.0, 0.0) == BudgetFit.WITHIN_BUDGET
    assert classify_budget_fit(1.0, 0.0) == BudgetFit.OVER_BUDGET
    assert classify_budget_fit(5000.0, 0.0) == BudgetFit.OVER_BUDGET


def test_extreme_budgets() -> None:
    cost_usd = build_cost_breakdown(
        tuition_fees=30000.0,
        travel_commute=1500.0,
        food=5000.0,
        entertainment=1500.0,
        activities=1000.0,
    )
    high = build_cost_summary(cost_usd, user_annual_budget_usd=10_000_000.0)
    assert high.budget_fit == BudgetFit.WITHIN_BUDGET
    assert high.budget_delta_display > 9_000_000.0

    tiny = build_cost_summary(cost_usd, user_annual_budget_usd=0.01)
    assert tiny.budget_fit == BudgetFit.OVER_BUDGET
    assert tiny.budget_delta_display < 0.0


@pytest.mark.parametrize(
    ("cost", "budget", "expected"),
    [
        (99.99, 100.0, BudgetFit.WITHIN_BUDGET),
        (100.00, 100.0, BudgetFit.WITHIN_BUDGET),
        (100.01, 100.0, BudgetFit.STRETCH),
        (115.00, 100.0, BudgetFit.STRETCH),
        (115.01, 100.0, BudgetFit.OVER_BUDGET),
        (230.00, 200.0, BudgetFit.STRETCH),
        (230.01, 200.0, BudgetFit.OVER_BUDGET),
        (11500.00, 10000.0, BudgetFit.STRETCH),
        (11500.01, 10000.0, BudgetFit.OVER_BUDGET),
    ],
)
def test_budget_fit_exact_boundaries(
    cost: float, budget: float, expected: BudgetFit
) -> None:
    assert classify_budget_fit(cost, budget) == expected


@pytest.mark.parametrize(
    "display_currency",
    [CurrencyCode.USD, CurrencyCode.EUR, CurrencyCode.JPY, CurrencyCode.KRW],
)
def test_budget_fit_currency_invariance(display_currency: CurrencyCode) -> None:
    cost_usd = build_cost_breakdown(
        tuition_fees=10000.0,
        travel_commute=1000.0,
        food=3000.0,
        entertainment=1000.0,
        activities=500.0,
    )
    within = build_cost_summary(
        cost_usd, user_annual_budget_usd=16000.0, display_currency=display_currency
    )
    assert within.budget_fit == BudgetFit.WITHIN_BUDGET
    assert within.budget_delta_display >= 0.0

    stretch = build_cost_summary(
        cost_usd, user_annual_budget_usd=14500.0, display_currency=display_currency
    )
    assert stretch.budget_fit == BudgetFit.STRETCH
    assert stretch.budget_delta_display < 0.0

    over = build_cost_summary(
        cost_usd, user_annual_budget_usd=10000.0, display_currency=display_currency
    )
    assert over.budget_fit == BudgetFit.OVER_BUDGET
    assert over.budget_delta_display < 0.0


def test_build_cost_summary_without_budget() -> None:
    cost_usd = build_cost_breakdown(
        tuition_fees=15000.0,
        travel_commute=1200.0,
        food=4000.0,
        entertainment=1300.0,
        activities=700.0,
    )
    summary = build_cost_summary(
        cost_usd,
        user_annual_budget_usd=None,
        display_currency=CurrencyCode.GBP,
        scholarship_note="Merit grant available",
        part_time_work_note="20 hrs/wk",
    )
    assert summary.budget_fit == BudgetFit.WITHIN_BUDGET
    assert summary.budget_delta_display == 0.0
    assert summary.display.currency == CurrencyCode.GBP
    assert summary.scholarship_note == "Merit grant available"
    assert summary.part_time_work_note == "20 hrs/wk"


@pytest.mark.parametrize("bad_value", [-0.01, -500.0, math.nan, math.inf, -math.inf])
def test_negative_and_non_finite_rejected(bad_value: float) -> None:
    with pytest.raises(ValueError):
        convert_from_usd(bad_value, CurrencyCode.EUR)
    with pytest.raises(ValueError):
        convert_to_usd(bad_value, CurrencyCode.EUR)
    with pytest.raises(ValueError):
        normalize_budget_to_usd(bad_value, BudgetPeriod.ANNUAL, CurrencyCode.USD)
    with pytest.raises(ValueError):
        build_cost_breakdown(
            tuition_fees=bad_value,
            travel_commute=100.0,
            food=100.0,
            entertainment=100.0,
            activities=100.0,
        )
    with pytest.raises(ValueError):
        classify_budget_fit(bad_value, 1000.0)
    with pytest.raises(ValueError):
        classify_budget_fit(1000.0, bad_value)
