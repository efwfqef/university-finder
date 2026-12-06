"""5-category cost accounting, currency conversion, and budget-fit classification."""

from __future__ import annotations

import math
from collections.abc import Mapping
from decimal import Decimal

from university_finder.domain.models import (
    BudgetFit,
    BudgetPeriod,
    CostBreakdown5,
    CostSummary,
    CurrencyCode,
)

# Units of currency per 1 USD (Frankfurter snapshot 2026-11-27 fallback).
FALLBACK_FX_RATES: dict[CurrencyCode, float] = {
    CurrencyCode.USD: 1.0,
    CurrencyCode.EUR: 0.9127,
    CurrencyCode.GBP: 0.7621,
    CurrencyCode.CAD: 1.4245,
    CurrencyCode.AUD: 1.4996,
    CurrencyCode.JPY: 159.54,
    CurrencyCode.SGD: 1.2898,
    CurrencyCode.KRW: 1334.9,
    CurrencyCode.CHF: 0.8357,
    CurrencyCode.CZK: 22.301,
    CurrencyCode.PLN: 4.0776,
}


def _validate_non_negative_finite(value: float, name: str) -> float:
    if not math.isfinite(value) or value < 0.0:
        raise ValueError(f"{name} must be finite and >= 0, got {value}")
    return float(value)


def get_fx_rate(
    currency: CurrencyCode,
    fx_rates: Mapping[CurrencyCode | str, float] | None = None,
) -> float:
    """Return effective FX rate (units per 1 USD), falling back on missing/bad overrides."""
    if currency == CurrencyCode.USD:
        return 1.0

    if fx_rates is not None:
        raw_rate: float | None = None
        if currency in fx_rates:
            raw_rate = fx_rates[currency]
        elif currency.value in fx_rates:
            raw_rate = fx_rates[currency.value]

        if raw_rate is not None and math.isfinite(raw_rate) and raw_rate > 0.0:
            return float(raw_rate)

    return FALLBACK_FX_RATES[currency]


def get_effective_fx_rates(
    fx_rates: Mapping[CurrencyCode | str, float] | None = None,
) -> dict[str, float]:
    """Return a complete mapping of all 11 supported currency codes to positive rates."""
    return {currency.value: get_fx_rate(currency, fx_rates) for currency in CurrencyCode}


def convert_from_usd(
    amount_usd: float,
    target_currency: CurrencyCode,
    fx_rates: Mapping[CurrencyCode | str, float] | None = None,
) -> float:
    """Convert a USD amount to target_currency rounded to 2 decimal places."""
    validated = _validate_non_negative_finite(amount_usd, "amount_usd")
    rate = get_fx_rate(target_currency, fx_rates)
    return round(validated * rate, 2)


def convert_to_usd(
    amount: float,
    source_currency: CurrencyCode,
    fx_rates: Mapping[CurrencyCode | str, float] | None = None,
) -> float:
    """Convert an amount in source_currency to USD rounded to 2 decimal places."""
    validated = _validate_non_negative_finite(amount, "amount")
    rate = get_fx_rate(source_currency, fx_rates)
    return round(validated / rate, 2)


def normalize_budget_to_usd(
    amount: float,
    period: BudgetPeriod,
    currency: CurrencyCode,
    fx_rates: Mapping[CurrencyCode | str, float] | None = None,
) -> float:
    """Normalize an annual or monthly user budget in any supported currency to annual USD."""
    validated = _validate_non_negative_finite(amount, "amount")
    annual_amount = validated * 12.0 if period == BudgetPeriod.MONTHLY else validated
    return convert_to_usd(annual_amount, currency, fx_rates)


def build_cost_breakdown(
    *,
    tuition_fees: float,
    travel_commute: float,
    food: float,
    entertainment: float,
    activities: float,
    currency: CurrencyCode = CurrencyCode.USD,
) -> CostBreakdown5:
    """Construct CostBreakdown5 using category-first rounding to preserve exact sum invariants."""
    t = round(_validate_non_negative_finite(tuition_fees, "tuition_fees"), 2)
    tr = round(_validate_non_negative_finite(travel_commute, "travel_commute"), 2)
    f = round(_validate_non_negative_finite(food, "food"), 2)
    e = round(_validate_non_negative_finite(entertainment, "entertainment"), 2)
    a = round(_validate_non_negative_finite(activities, "activities"), 2)
    annual_total = round(t + tr + f + e + a, 2)
    monthly_total = round(annual_total / 12.0, 2)
    return CostBreakdown5(
        tuition_fees=t,
        travel_commute=tr,
        food=f,
        entertainment=e,
        activities=a,
        annual_total=annual_total,
        monthly_total=monthly_total,
        currency=currency,
    )


def convert_cost_breakdown(
    annual_usd: CostBreakdown5,
    target_currency: CurrencyCode,
    fx_rates: Mapping[CurrencyCode | str, float] | None = None,
) -> CostBreakdown5:
    """Convert a USD CostBreakdown5 to target_currency using category-first rounding."""
    if annual_usd.currency != CurrencyCode.USD:
        raise ValueError("annual_usd must be denominated in USD")
    if target_currency == CurrencyCode.USD:
        return annual_usd

    return build_cost_breakdown(
        tuition_fees=convert_from_usd(annual_usd.tuition_fees, target_currency, fx_rates),
        travel_commute=convert_from_usd(annual_usd.travel_commute, target_currency, fx_rates),
        food=convert_from_usd(annual_usd.food, target_currency, fx_rates),
        entertainment=convert_from_usd(annual_usd.entertainment, target_currency, fx_rates),
        activities=convert_from_usd(annual_usd.activities, target_currency, fx_rates),
        currency=target_currency,
    )


def classify_budget_fit(
    annual_cost_usd: float,
    user_annual_budget_usd: float,
    stretch_multiplier: float = 1.15,
) -> BudgetFit:
    """Classify cost against user budget using exact Decimal thresholds."""
    cost_val = _validate_non_negative_finite(annual_cost_usd, "annual_cost_usd")
    budget_val = _validate_non_negative_finite(user_annual_budget_usd, "user_annual_budget_usd")
    if not math.isfinite(stretch_multiplier) or stretch_multiplier < 1.0:
        raise ValueError(f"stretch_multiplier must be finite and >= 1.0, got {stretch_multiplier}")

    cost_dec = Decimal(str(round(cost_val, 2)))
    budget_dec = Decimal(str(round(budget_val, 2)))
    if budget_dec == Decimal("0"):
        return BudgetFit.WITHIN_BUDGET if cost_dec == Decimal("0") else BudgetFit.OVER_BUDGET

    stretch_cap = budget_dec * Decimal(str(stretch_multiplier))
    if cost_dec <= budget_dec:
        return BudgetFit.WITHIN_BUDGET
    if cost_dec <= stretch_cap:
        return BudgetFit.STRETCH
    return BudgetFit.OVER_BUDGET


def build_cost_summary(
    annual_usd: CostBreakdown5,
    *,
    user_annual_budget_usd: float | None = None,
    display_currency: CurrencyCode = CurrencyCode.USD,
    fx_rates: Mapping[CurrencyCode | str, float] | None = None,
    scholarship_note: str = "",
    part_time_work_note: str = "",
    stretch_multiplier: float = 1.15,
) -> CostSummary:
    """Build a dual-currency CostSummary with budget-fit classification and surplus/shortfall."""
    display = convert_cost_breakdown(annual_usd, display_currency, fx_rates)
    if user_annual_budget_usd is None:
        budget_fit = BudgetFit.WITHIN_BUDGET
        budget_delta_display = 0.0
    else:
        validated_budget = _validate_non_negative_finite(
            user_annual_budget_usd, "user_annual_budget_usd"
        )
        budget_fit = classify_budget_fit(
            annual_usd.annual_total, validated_budget, stretch_multiplier
        )
        user_budget_display = convert_from_usd(validated_budget, display_currency, fx_rates)
        budget_delta_display = round(user_budget_display - display.annual_total, 2)

    return CostSummary(
        annual_usd=annual_usd,
        display=display,
        budget_fit=budget_fit,
        budget_delta_display=budget_delta_display,
        scholarship_note=scholarship_note,
        part_time_work_note=part_time_work_note,
    )
