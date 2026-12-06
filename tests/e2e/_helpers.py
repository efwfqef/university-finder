from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

import pytest
from playwright.sync_api import ConsoleMessage, Error, Locator, Page, Request, Route

GRADE_TRACKS: tuple[str, ...] = ("post-9th", "post-11th")

CURRENCIES: tuple[str, ...] = (
    "USD",
    "EUR",
    "GBP",
    "CAD",
    "AUD",
    "JPY",
    "SGD",
    "KRW",
    "CHF",
    "CZK",
    "PLN",
)

SUBJECT_IDS: tuple[str, ...] = (
    "mathematics",
    "physics",
    "chemistry",
    "biology",
    "computer_science",
    "literature_writing",
    "history_social",
    "economics_business",
    "art_design",
    "foreign_languages",
    "geography_earth",
    "pe_sports",
)

ACTIVITY_IDS: tuple[str, ...] = (
    "robotics_coding",
    "sports_athletics",
    "debate_mun",
    "music_theater",
    "volunteering_community",
    "entrepreneurship",
    "art_media",
    "research_olympiads",
    "outdoor_travel",
    "gaming_esports",
    "student_leadership",
    "maker_culinary",
)

LIFESTYLE_TAGS: tuple[str, ...] = (
    "large-metro",
    "campus-town",
    "mild-climate",
    "four-seasons",
    "english-friendly",
    "part-time-work-friendly",
    "low-tuition",
    "tech-hub",
)

EXPECTED_COUNTRIES: set[str] = {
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

VALID_FRESHNESS: set[str] = {"live", "cached", "builtin_fallback"}
VALID_BUDGET_FITS: set[str] = {"within_budget", "stretch", "over_budget"}

COST_CATEGORIES_5: tuple[str, ...] = (
    "tuition_fees",
    "travel_commute",
    "food",
    "entertainment",
    "activities",
)


@dataclass
class BrowserErrorMonitor:
    """Collects Playwright console errors, uncaught pageerrors, and unexpected request failures."""

    allow_external_request_failures: bool = False
    app_origin: str = ""
    console_errors: list[str] = field(default_factory=list)
    page_errors: list[str] = field(default_factory=list)
    request_failures: list[str] = field(default_factory=list)

    def attach(self, page: Page) -> None:
        def _on_console(msg: ConsoleMessage) -> None:
            if msg.type == "error":
                loc = msg.location
                self.console_errors.append(
                    f"[console.error] {msg.text} "
                    f"({loc.get('url', '')}:{loc.get('lineNumber', 0)})"
                )

        def _on_pageerror(exc: Error) -> None:
            name = exc.name or "Error"
            self.page_errors.append(f"[pageerror] {name}: {exc.message}")

        def _on_requestfailed(req: Request) -> None:
            if req.failure == "net::ERR_ABORTED":
                return
            if self.allow_external_request_failures and not req.url.startswith(self.app_origin):
                return
            self.request_failures.append(
                f"[requestfailed] {req.method} {req.url} -> {req.failure}"
            )

        page.on("console", _on_console)
        page.on("pageerror", _on_pageerror)
        page.on("requestfailed", _on_requestfailed)

    def all_errors(self) -> list[str]:
        return [*self.console_errors, *self.page_errors, *self.request_failures]

    def assert_clean(self) -> None:
        errors = self.all_errors()
        if errors:
            joined = "\n".join(errors)
            pytest.fail(f"Browser runtime/console/network errors detected:\n{joined}")


def flatten_strings(obj: object) -> str:
    """Recursively join all string values inside a JSON structure for semantic assertions."""
    parts: list[str] = []
    if isinstance(obj, str):
        parts.append(obj)
    elif isinstance(obj, dict):
        for val in obj.values():
            parts.append(flatten_strings(val))
    elif isinstance(obj, list):
        for item in obj:
            parts.append(flatten_strings(item))
    return " ".join(p for p in parts if p)


def extract_institution_id(inst: dict[str, Any]) -> str:
    """Defensively extract an institution identifier."""
    for key in ("id", "institution_id", "slug"):
        val = inst.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    raise AssertionError(f"Missing institution ID in keys {list(inst.keys())}")


def extract_institution_name(inst: dict[str, Any]) -> str:
    """Defensively extract an institution display name."""
    for key in ("name", "title", "institution_name"):
        val = inst.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    raise AssertionError(f"Missing institution name in keys {list(inst.keys())}")


def extract_institution_track(inst: dict[str, Any]) -> str:
    """Defensively extract an institution's grade track."""
    for key in ("grade_track", "track", "eligible_track"):
        val = inst.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    raise AssertionError(f"Missing grade_track in keys {list(inst.keys())}")


def extract_country_code(country: dict[str, Any]) -> str:
    """Defensively extract an ISO 2-letter country code from a country profile."""
    for key in ("code", "cca2", "country_code", "iso2"):
        val = country.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip().upper()
    raise AssertionError(f"Missing country code in keys {list(country.keys())}")


def extract_institution_country_code(item: dict[str, Any]) -> str:
    """Extract country code from an institution wrapper or institution object."""
    country = item.get("country")
    if isinstance(country, dict):
        return extract_country_code(country)
    if isinstance(country, str) and country.strip():
        return country.strip().upper()
    inst = item.get("institution")
    if isinstance(inst, dict):
        for key in ("country_code", "cca2", "country"):
            val = inst.get(key)
            if isinstance(val, str) and val.strip():
                return val.strip().upper()
    for key in ("country_code", "cca2"):
        val = item.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip().upper()
    raise AssertionError(f"Unable to extract country code from keys {list(item.keys())}")


def extract_major_id(major: dict[str, Any]) -> str:
    """Defensively extract a major identifier."""
    for key in ("id", "major_id", "slug"):
        val = major.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    nested = major.get("major")
    if isinstance(nested, dict):
        return extract_major_id(nested)
    raise AssertionError(f"Missing major ID in keys {list(major.keys())}")


def extract_major_name(major: dict[str, Any]) -> str:
    """Defensively extract a major display name."""
    for key in ("name", "title", "major_name"):
        val = major.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    nested = major.get("major")
    if isinstance(nested, dict):
        return extract_major_name(nested)
    raise AssertionError(f"Missing major name in keys {list(major.keys())}")


def extract_schedule(inst: dict[str, Any]) -> dict[str, Any]:
    """Defensively extract ScheduleDetails dict from an institution record."""
    for key in ("schedule", "schedule_details"):
        val = inst.get(key)
        if isinstance(val, dict):
            return val
    raise AssertionError(f"Missing schedule details in keys {list(inst.keys())}")


def extract_option_id(option: object) -> str:
    """Extract canonical ID string from a quiz option entry (str or dict)."""
    if isinstance(option, str):
        return option
    if isinstance(option, dict):
        for key in ("id", "code", "cca2", "value", "subject_id", "activity_id", "tag"):
            val = option.get(key)
            if isinstance(val, str) and val.strip():
                return val.strip()
    raise AssertionError(f"Cannot extract option ID from {option!r}")


def extract_languages_from_options(options: dict[str, Any]) -> list[str]:
    """Extract language option tokens from /api/quiz/options response."""
    raw = options.get("languages", [])
    result: list[str] = []
    if isinstance(raw, list):
        for item in raw:
            if isinstance(item, str) and item.strip():
                result.append(item.strip())
            elif isinstance(item, dict):
                for key in ("id", "code", "name", "label", "value"):
                    val = item.get(key)
                    if isinstance(val, str) and val.strip():
                        result.append(val.strip())
                        break
    return result


def verify_cost_breakdown_5(
    breakdown: dict[str, Any],
    expected_currency: str | None = None,
    tolerance: float = 0.02,
) -> None:
    """Assert 5-category cost accounting invariants on a CostBreakdown5 dict."""
    cat_sum = 0.0
    for cat in COST_CATEGORIES_5:
        assert cat in breakdown, f"Missing cost category {cat}"
        raw_val = breakdown[cat]
        assert isinstance(raw_val, (int, float)), f"{cat} must be numeric, got {raw_val!r}"
        val = float(raw_val)
        assert math.isfinite(val), f"{cat} must be finite, got {val!r}"
        assert val >= 0.0, f"{cat} must be non-negative, got {val}"
        cat_sum += val

    assert "annual_total" in breakdown, "Missing annual_total"
    assert "monthly_total" in breakdown, "Missing monthly_total"
    assert "currency" in breakdown, "Missing currency"

    annual_total = float(breakdown["annual_total"])
    monthly_total = float(breakdown["monthly_total"])
    assert math.isfinite(annual_total) and annual_total >= 0.0
    assert math.isfinite(monthly_total) and monthly_total >= 0.0

    expected_annual = round(cat_sum, 2)
    assert abs(expected_annual - annual_total) <= tolerance, (
        f"annual_total mismatch: sum(5)={expected_annual} vs annual_total={annual_total}"
    )
    expected_monthly = round(annual_total / 12.0, 2)
    assert abs(expected_monthly - monthly_total) <= tolerance, (
        f"monthly_total mismatch: annual/12={expected_monthly} vs monthly_total={monthly_total}"
    )

    currency = breakdown["currency"]
    assert currency in CURRENCIES, f"Unexpected currency {currency!r}"
    if expected_currency is not None:
        assert currency == expected_currency, (
            f"Expected currency {expected_currency}, got {currency}"
        )


def verify_cost_summary(
    cost_summary: dict[str, Any],
    expected_currency: str | None = None,
    tolerance: float = 0.02,
) -> None:
    """Assert CostSummary structure, 5-category invariants, and notes."""
    assert "annual_usd" in cost_summary and isinstance(cost_summary["annual_usd"], dict)
    assert "display" in cost_summary and isinstance(cost_summary["display"], dict)
    verify_cost_breakdown_5(
        cost_summary["annual_usd"],
        expected_currency="USD",
        tolerance=tolerance,
    )
    verify_cost_breakdown_5(
        cost_summary["display"],
        expected_currency=expected_currency,
        tolerance=tolerance,
    )
    fit = cost_summary.get("budget_fit")
    assert fit in VALID_BUDGET_FITS, f"Invalid budget_fit: {fit!r}"
    delta = cost_summary.get("budget_delta_display")
    assert isinstance(delta, (int, float)) and math.isfinite(float(delta))
    scholarship_note = cost_summary.get("scholarship_note")
    work_note = cost_summary.get("part_time_work_note")
    assert isinstance(scholarship_note, str) and scholarship_note.strip()
    assert isinstance(work_note, str) and work_note.strip()


def verify_schedule_details(sched: dict[str, Any]) -> None:
    """Assert 3-part ScheduleDetails completeness per PROJECT.md § 3."""
    how = sched.get("how_it_works")
    assert isinstance(how, dict), "how_it_works must be a dict"
    for key in ("admissions_process", "credit_and_study_system", "attendance_and_grading"):
        val = how.get(key)
        assert isinstance(val, str) and val.strip(), f"Missing/empty how_it_works.{key}"

    req = sched.get("what_is_required")
    assert isinstance(req, dict), "what_is_required must be a dict"
    for key in (
        "academic_prerequisites",
        "standardized_exams",
        "language_requirement",
        "portfolio_or_interview",
        "age_and_guardian_rule",
    ):
        val = req.get(key)
        assert isinstance(val, str) and val.strip(), f"Missing/empty what_is_required.{key}"

    when = sched.get("when_it_takes_place")
    assert isinstance(when, dict), "when_it_takes_place must be a dict"
    for key in ("academic_calendar", "typical_class_hours", "visa_lead_time"):
        val = when.get(key)
        assert isinstance(val, str) and val.strip(), f"Missing/empty when_it_takes_place.{key}"

    daily = when.get("daily_schedule")
    assert isinstance(daily, list) and len(daily) >= 1, "daily_schedule must be non-empty"
    for entry in daily:
        assert isinstance(entry, dict)
        assert isinstance(entry.get("time_window"), str) and entry["time_window"].strip()
        assert isinstance(entry.get("activity"), str) and entry["activity"].strip()

    timeline = when.get("admissions_timeline")
    assert isinstance(timeline, list) and len(timeline) >= 1, (
        "admissions_timeline must be non-empty"
    )
    for entry in timeline:
        assert isinstance(entry, dict)
        assert isinstance(entry.get("window"), str) and entry["window"].strip()
        assert isinstance(entry.get("milestone"), str) and entry["milestone"].strip()


def build_quiz_payload(
    *,
    grade_track: str = "post-9th",
    subject_overrides: dict[str, tuple[int, int]] | None = None,
    default_knowledge: int = 3,
    default_enjoyment: int = 3,
    preferred_activities: list[str] | None = None,
    budget_amount: float = 22000.0,
    budget_period: str = "annual",
    currency: str = "USD",
    preferred_countries: list[str] | None = None,
    preferred_languages: list[str] | None = None,
    lifestyle_tags: list[str] | None = None,
    strict_country_filter: bool = False,
    max_budget_filter_only: bool = False,
) -> dict[str, Any]:
    """Build a canonical QuizSubmission payload conforming to PROJECT.md § 4."""
    overrides = subject_overrides or {}
    ratings: list[dict[str, Any]] = []
    for sid in SUBJECT_IDS:
        k_val, e_val = overrides.get(sid, (default_knowledge, default_enjoyment))
        ratings.append(
            {
                "subject_id": sid,
                "knowledge": k_val,
                "enjoyment": e_val,
            }
        )
    return {
        "grade_track": grade_track,
        "subject_ratings": ratings,
        "preferred_activities": list(preferred_activities or []),
        "budget_amount": budget_amount,
        "budget_period": budget_period,
        "currency": currency,
        "preferred_countries": list(preferred_countries or []),
        "preferred_languages": list(preferred_languages or []),
        "lifestyle_tags": list(lifestyle_tags or []),
        "strict_country_filter": strict_country_filter,
        "max_budget_filter_only": max_budget_filter_only,
    }


def open_app(page: Page, server_url: str) -> None:
    """Navigate to the SPA root and wait for core shell controls."""
    page.goto(server_url, wait_until="domcontentloaded")
    page.locator('[data-testid="nav-quiz"]').wait_for(state="visible")
    page.locator('[data-testid="data-freshness-badge"]').wait_for(state="visible")


def is_toggle_active(locator: Locator) -> bool:
    """Check whether a checkbox, radio, or toggle button is currently active."""
    tag = locator.evaluate("el => el.tagName.toUpperCase()")
    if tag == "INPUT":
        return locator.is_checked()
    nested_input = locator.locator('input[type="checkbox"], input[type="radio"]')
    if nested_input.count() > 0:
        return nested_input.first.is_checked()
    aria_pressed = locator.get_attribute("aria-pressed")
    if aria_pressed is not None:
        return aria_pressed.lower() == "true"
    aria_checked = locator.get_attribute("aria-checked")
    if aria_checked is not None:
        return aria_checked.lower() == "true"
    data_selected = locator.get_attribute("data-selected")
    if data_selected is not None:
        return data_selected.lower() in {"true", "1", "yes"}
    classes = (locator.get_attribute("class") or "").split()
    return any(c in {"active", "selected", "is-active", "is-selected", "checked"} for c in classes)


def set_toggle(locator: Locator, desired: bool) -> None:
    """Set a checkbox or toggle button to desired boolean state."""
    locator.scroll_into_view_if_needed()
    tag = locator.evaluate("el => el.tagName.toUpperCase()")
    if tag == "INPUT":
        input_type = (locator.get_attribute("type") or "").lower()
        if input_type in {"checkbox", "radio"}:
            locator.set_checked(desired)
            return
    else:
        nested_input = locator.locator('input[type="checkbox"], input[type="radio"]')
        if nested_input.count() > 0:
            if nested_input.first.is_visible():
                nested_input.first.set_checked(desired)
                return
            if nested_input.first.is_checked() != desired:
                locator.click()
            return
    if is_toggle_active(locator) != desired:
        locator.click()


def select_grade_track(page: Page, track: str) -> None:
    """Select post-9th or post-11th track on Quiz Step 1."""
    ctrl = page.locator(f'[data-testid="track-{track}"]').first
    ctrl.wait_for(state="visible")
    tag = ctrl.evaluate("el => el.tagName.toUpperCase()")
    if tag == "INPUT":
        ctrl.check()
    else:
        nested_radio = ctrl.locator('input[type="radio"]')
        if nested_radio.count() > 0:
            nested_radio.first.check()
        else:
            ctrl.click()


def _set_single_rating(ctrl: Locator, value: int) -> None:
    ctrl.scroll_into_view_if_needed()
    tag = ctrl.evaluate("el => el.tagName.toUpperCase()")
    val_str = str(value)
    if tag == "SELECT":
        ctrl.select_option(val_str)
        return
    if tag == "INPUT":
        input_type = (ctrl.get_attribute("type") or "").lower()
        if input_type == "range":
            ctrl.evaluate(
                """(el, val) => {
                    el.value = String(val);
                    el.dispatchEvent(new Event('input', { bubbles: true }));
                    el.dispatchEvent(new Event('change', { bubbles: true }));
                }""",
                value,
            )
        else:
            ctrl.fill(val_str)
            ctrl.dispatch_event("change")
        return
    by_data = ctrl.locator(f'[data-value="{val_str}"]')
    if by_data.count() > 0:
        by_data.first.click()
        return
    by_btn = ctrl.get_by_role("button", name=val_str, exact=True)
    if by_btn.count() > 0:
        by_btn.first.click()
        return
    by_radio = ctrl.get_by_role("radio", name=val_str, exact=True)
    if by_radio.count() > 0:
        by_radio.first.check()
        return
    nested_input = ctrl.locator("input, select")
    if nested_input.count() > 0:
        _set_single_rating(nested_input.first, value)
        return
    raise AssertionError(f"Unsupported rating control tag={tag}")


def set_subject_rating(
    page: Page,
    subject_id: str,
    knowledge: int,
    enjoyment: int,
) -> None:
    """Set independent 1-5 knowledge and enjoyment ratings for a subject on Step 2."""
    k_ctrl = page.locator(f'[data-testid="subject-{subject_id}-knowledge"]').first
    e_ctrl = page.locator(f'[data-testid="subject-{subject_id}-enjoyment"]').first
    k_ctrl.wait_for(state="visible")
    _set_single_rating(k_ctrl, knowledge)
    _set_single_rating(e_ctrl, enjoyment)


def get_rating_value(locator: Locator) -> str:
    """Read the current 1-5 value from a <select>, <input>, or button/radio rating control."""
    tag = locator.evaluate("el => el.tagName.toUpperCase()")
    if tag in {"SELECT", "INPUT"}:
        return locator.input_value().strip()

    data_items = locator.locator("[data-value]")
    for idx in range(data_items.count()):
        item = data_items.nth(idx)
        if is_toggle_active(item):
            val = (item.get_attribute("data-value") or "").strip()
            if val:
                return val

    btns = locator.locator('button, [role="button"]')
    for idx in range(btns.count()):
        btn = btns.nth(idx)
        if is_toggle_active(btn):
            val = (btn.get_attribute("data-value") or btn.inner_text()).strip()
            if val:
                return val

    checked_radios = locator.locator('input[type="radio"]:checked')
    if checked_radios.count() > 0:
        val = (
            checked_radios.first.get_attribute("value")
            or checked_radios.first.get_attribute("data-value")
            or ""
        ).strip()
        if val:
            return val

    checked_role_radios = locator.locator('[role="radio"][aria-checked="true"]')
    if checked_role_radios.count() > 0:
        first_role = checked_role_radios.first
        val = (
            first_role.get_attribute("data-value")
            or first_role.get_attribute("value")
            or first_role.inner_text()
        ).strip()
        if val:
            return val

    nested_input = locator.locator("input, select")
    if nested_input.count() > 0:
        return get_rating_value(nested_input.first)

    for attr in ("data-value", "aria-valuenow"):
        raw = locator.get_attribute(attr)
        if raw is not None and raw.strip():
            return raw.strip()

    raise AssertionError(f"Unsupported rating control for reading value tag={tag}")


def set_select_or_control(locator: Locator, value: str) -> None:
    """Set value on a <select>, <input>, or clickable option container."""
    locator.scroll_into_view_if_needed()
    tag = locator.evaluate("el => el.tagName.toUpperCase()")
    if tag == "SELECT":
        locator.select_option(value)
        return
    if tag == "INPUT":
        locator.fill(value)
        locator.dispatch_event("input")
        locator.dispatch_event("change")
        return
    opt = locator.locator(f'[data-value="{value}"]')
    if opt.count() > 0:
        opt.first.click()
        return
    btn = locator.get_by_role("button", name=value, exact=False)
    if btn.count() > 0:
        btn.first.click()
        return
    raise AssertionError(f"Cannot set value {value!r} on element tag={tag}")


def fill_budget_step(
    page: Page,
    amount: float | int | str,
    period: str = "annual",
    currency: str = "USD",
) -> None:
    """Populate Step 4 budget amount, period, and currency."""
    amount_input = page.locator('[data-testid="budget-amount-input"]').first
    amount_input.wait_for(state="visible")
    amount_input.fill(str(amount))
    amount_input.dispatch_event("input")
    amount_input.dispatch_event("change")

    period_ctrl = page.locator('[data-testid="budget-period-select"]').first
    set_select_or_control(period_ctrl, period)

    currency_ctrl = page.locator('[data-testid="budget-currency-select"]').first
    set_select_or_control(currency_ctrl, currency)


def select_country_toggle(page: Page, cca2: str, desired: bool = True) -> None:
    """Toggle a country preference on Step 5."""
    loc = page.locator(
        f'[data-testid="country-{cca2.upper()}"], [data-testid="country-{cca2.lower()}"]'
    ).first
    loc.wait_for(state="visible")
    set_toggle(loc, desired)


def select_language_toggle(page: Page, language: str, desired: bool = True) -> None:
    """Toggle a language preference on Step 5 defensively."""
    exact = page.locator(
        f'[data-testid="lang-{language}"], [data-testid="lang-{language.lower()}"]'
    )
    if exact.count() > 0:
        set_toggle(exact.first, desired)
        return
    candidates = page.locator('[data-testid^="lang-"]')
    count = candidates.count()
    target_lower = language.lower()
    for idx in range(count):
        item = candidates.nth(idx)
        text = (item.inner_text() or "").strip().lower()
        testid = (item.get_attribute("data-testid") or "").lower()
        if target_lower in text or target_lower in testid:
            set_toggle(item, desired)
            return
    raise AssertionError(f"Language toggle for {language!r} not found")


def select_lifestyle_toggle(page: Page, tag: str, desired: bool = True) -> None:
    """Toggle a lifestyle tag on Step 5."""
    loc = page.locator(f'[data-testid="lifestyle-{tag}"]').first
    loc.wait_for(state="visible")
    set_toggle(loc, desired)


def complete_quiz_ui(
    page: Page,
    *,
    grade_track: str = "post-9th",
    subject_ratings: dict[str, tuple[int, int]] | None = None,
    activities: list[str] | None = None,
    budget_amount: float | int = 22000,
    budget_period: str = "annual",
    currency: str = "USD",
    countries: list[str] | None = None,
    languages: list[str] | None = None,
    lifestyle_tags: list[str] | None = None,
    strict_country: bool = False,
) -> None:
    """Walk the 5-step quiz via UI controls and submit to results-view."""
    start_btn = page.locator('[data-testid="start-quiz-btn"]')
    if start_btn.count() > 0 and start_btn.first.is_visible():
        start_btn.first.click()
    else:
        page.locator('[data-testid="nav-quiz"]').first.click()

    page.locator('[data-testid="quiz-step-1"]').wait_for(state="visible")
    select_grade_track(page, grade_track)
    page.locator('[data-testid="quiz-next-btn"]').click()

    page.locator('[data-testid="quiz-step-2"]').wait_for(state="visible")
    for sid, (k_val, e_val) in (subject_ratings or {}).items():
        set_subject_rating(page, sid, k_val, e_val)
    page.locator('[data-testid="quiz-next-btn"]').click()

    page.locator('[data-testid="quiz-step-3"]').wait_for(state="visible")
    for aid in activities or []:
        act_loc = page.locator(f'[data-testid="activity-{aid}"]').first
        act_loc.wait_for(state="visible")
        set_toggle(act_loc, True)
    page.locator('[data-testid="quiz-next-btn"]').click()

    page.locator('[data-testid="quiz-step-4"]').wait_for(state="visible")
    fill_budget_step(page, budget_amount, budget_period, currency)
    page.locator('[data-testid="quiz-next-btn"]').click()

    page.locator('[data-testid="quiz-step-5"]').wait_for(state="visible")
    for cca2 in countries or []:
        select_country_toggle(page, cca2, True)
    for lang in languages or []:
        select_language_toggle(page, lang, True)
    for tag in lifestyle_tags or []:
        select_lifestyle_toggle(page, tag, True)
    if strict_country:
        strict_loc = page.locator('[data-testid="strict-country-toggle"]').first
        set_toggle(strict_loc, True)

    page.locator('[data-testid="quiz-submit-btn"]').click()
    page.locator('[data-testid="results-view"]').wait_for(state="visible")


def collect_card_ids(page: Page, prefix: str) -> list[str]:
    """Return all institution/major IDs for rendered cards matching [data-testid^=prefix]."""
    cards = page.locator(f'[data-testid^="{prefix}"]')
    count = cards.count()
    ids: list[str] = []
    for idx in range(count):
        testid = cards.nth(idx).get_attribute("data-testid")
        if testid and testid.startswith(prefix):
            ids.append(testid[len(prefix) :])
    return ids


def open_detail_modal_from_card(page: Page, card_locator: Locator) -> Locator:
    """Open the institution detail modal from a result or explorer card."""
    card_locator.scroll_into_view_if_needed()
    detail_btn = card_locator.locator(
        '[data-testid^="detail-btn-"], '
        'button:not([data-testid^="shortlist-toggle-"])'
    )
    if detail_btn.count() > 0:
        detail_btn.first.click()
    else:
        card_locator.click()
    modal = page.locator('[data-testid="institution-detail-modal"]')
    modal.wait_for(state="visible")
    return modal


def ensure_modal_section_visible(
    modal: Locator,
    section_testid: str,
    tab_keywords: tuple[str, ...],
) -> Locator:
    """Ensure a detail modal section (flat or tabbed) is visible and return its Locator."""
    section = modal.locator(f'[data-testid="{section_testid}"]')
    if section.count() > 0 and section.first.is_visible():
        return section.first

    tab_buttons = modal.locator('button, [role="tab"]')
    count = tab_buttons.count()
    for idx in range(count):
        btn = tab_buttons.nth(idx)
        label = (btn.inner_text() or "").strip().lower()
        testid = (btn.get_attribute("data-testid") or "").lower()
        if any(kw in label or kw in testid for kw in tab_keywords):
            btn.click()
            break

    section.first.wait_for(state="visible")
    return section.first


def close_detail_modal(page: Page) -> None:
    """Close the institution detail modal using detail-close-btn."""
    modal = page.locator('[data-testid="institution-detail-modal"]')
    page.locator('[data-testid="detail-close-btn"]').first.click()
    modal.wait_for(state="hidden")


def wait_for_preset_transition(page: Page) -> None:
    """Wait for a preset click to settle on either quiz-step-1 or results-view."""
    page.locator(
        '[data-testid="quiz-step-1"], [data-testid="results-view"]'
    ).first.wait_for(state="visible")


def extract_card_heading(card_locator: Locator) -> str | None:
    """Extract an institution card's heading text if present."""
    heading = card_locator.locator("h2, h3, h4")
    if heading.count() > 0:
        txt = (heading.first.inner_text() or "").strip()
        if txt:
            return txt
    return None


def is_institution_in_compare_view(
    page: Page,
    inst_id: str,
    inst_name: str | None = None,
) -> bool:
    """Check whether inst_id (or inst_name) is rendered inside [data-testid='compare-view']."""
    compare_view = page.locator('[data-testid="compare-view"]')
    exact_loc = compare_view.locator(
        f'[data-testid="compare-card-{inst_id}"], '
        f'[data-testid="shortlist-toggle-{inst_id}"], '
        f'[data-testid="institution-card-{inst_id}"]'
    )
    if exact_loc.count() >= 1:
        return True
    if inst_name and inst_name.strip():
        view_txt = (compare_view.inner_text() or "").lower()
        if inst_name.strip().lower() in view_txt:
            return True
    return False


def assert_institution_in_compare_view(
    page: Page,
    inst_id: str,
    inst_name: str | None = None,
) -> None:
    """Assert that inst_id (by exact testid or inst_name) is present in compare-view."""
    assert is_institution_in_compare_view(page, inst_id, inst_name), (
        f"Expected institution {inst_id!r} (name={inst_name!r}) in compare-view"
    )


def assert_institution_not_in_compare_view(
    page: Page,
    inst_id: str,
    inst_name: str | None = None,
) -> None:
    """Assert that inst_id (by exact testid and inst_name) is absent from compare-view."""
    compare_view = page.locator('[data-testid="compare-view"]')
    exact_loc = compare_view.locator(
        f'[data-testid="compare-card-{inst_id}"], '
        f'[data-testid="shortlist-toggle-{inst_id}"], '
        f'[data-testid="institution-card-{inst_id}"]'
    )
    assert exact_loc.count() == 0, (
        f"Expected institution {inst_id!r} testid removed from compare-view"
    )
    if inst_name and inst_name.strip():
        view_txt = (compare_view.inner_text() or "").lower()
        assert inst_name.strip().lower() not in view_txt, (
            f"Expected institution name {inst_name!r} removed from compare-view"
        )


def install_external_block_guard(page: Page) -> list[str]:
    """Attach a Playwright route guard recording and blocking any non-localhost HTTP request."""
    blocked_urls: list[str] = []

    def _guard(route: Route) -> None:
        url = route.request.url
        if (
            url.startswith("http://127.0.0.1")
            or url.startswith("http://localhost")
            or url.startswith("data:")
            or url.startswith("blob:")
            or url.startswith("about:")
        ):
            route.continue_()
            return
        blocked_urls.append(url)
        route.abort()

    page.route("**/*", _guard)
    return blocked_urls
