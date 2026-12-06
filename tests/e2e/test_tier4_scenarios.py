from __future__ import annotations

import contextlib
import re
from collections.abc import Callable
from typing import Any

from playwright.sync_api import Browser, Page
from tests.e2e._helpers import (
    BrowserErrorMonitor,
    assert_institution_in_compare_view,
    assert_institution_not_in_compare_view,
    close_detail_modal,
    collect_card_ids,
    complete_quiz_ui,
    ensure_modal_section_visible,
    extract_card_heading,
    fill_budget_step,
    install_external_block_guard,
    open_app,
    open_detail_modal_from_card,
    set_select_or_control,
    set_toggle,
    wait_for_preset_transition,
)


def test_t4_scn_01_9th_grade_stem_robotics_full_journey(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    complete_quiz_ui(
        page,
        grade_track="post-9th",
        subject_ratings={
            "mathematics": (5, 5),
            "computer_science": (5, 5),
            "physics": (4, 4),
        },
        activities=["robotics_coding", "research_olympiads"],
        budget_amount=22000,
        budget_period="annual",
        currency="USD",
        countries=["JP", "DE", "SG"],
        lifestyle_tags=["tech-hub"],
        strict_country=False,
    )

    majors_text = page.locator('[data-testid="recommended-majors-list"]').inner_text().lower()
    assert any(
        kw in majors_text
        for kw in ("computer", "software", "robot", "engineer", "math", "data")
    )

    card_ids = collect_card_ids(page, "institution-card-")
    assert len(card_ids) >= 2

    modal = open_detail_modal_from_card(
        page, page.locator(f'[data-testid="institution-card-{card_ids[0]}"]').first
    )
    cost_sec = ensure_modal_section_visible(
        modal, "detail-cost-section", ("cost", "budget", "fee")
    )
    cost_txt = cost_sec.inner_text().lower()
    for kw in ("tuition", "food", "entertainment", "activit", "annual", "monthly"):
        assert kw in cost_txt
    assert "travel" in cost_txt or "commute" in cost_txt

    sched_sec = ensure_modal_section_visible(
        modal, "detail-schedule-section", ("schedule", "timing", "requirement")
    )
    sched_txt = sched_sec.inner_text().lower()
    assert any(kw in sched_txt for kw in ("guardian", "age", "minor", "parent"))
    assert any(kw in sched_txt for kw in ("visa", "calendar", "schedule", "timeline"))

    country_sec = ensure_modal_section_visible(
        modal, "detail-country-section", ("country", "visa", "living")
    )
    assert any(
        kw in country_sec.inner_text().lower()
        for kw in ("visa", "housing", "work", "health")
    )
    close_detail_modal(page)

    set_select_or_control(
        page.locator('[data-testid="results-currency-select"]').first, "EUR"
    )
    budget_ctrl = page.locator(
        '[data-testid="results-budget-input"], [data-testid="results-budget-slider"]'
    ).first
    set_select_or_control(budget_ctrl, "15000")
    within_toggle = page.locator('[data-testid="results-within-budget-only"]').first
    set_toggle(within_toggle, True)
    page.wait_for_timeout(150)

    filtered_ids = collect_card_ids(page, "institution-card-")
    if len(filtered_ids) >= 1:
        txt = page.locator(f'[data-testid="institution-card-{filtered_ids[0]}"]').inner_text()
        assert "EUR" in txt or "€" in txt

    if len(filtered_ids) < 2:
        set_toggle(within_toggle, False)
        page.wait_for_timeout(150)
        filtered_ids = collect_card_ids(page, "institution-card-")

    assert len(filtered_ids) >= 2
    names: dict[str, str | None] = {}
    for iid in filtered_ids[:2]:
        names[iid] = extract_card_heading(
            page.locator(f'[data-testid="institution-card-{iid}"]').first
        )
        page.locator(f'[data-testid="shortlist-toggle-{iid}"]').first.click()

    page.locator('[data-testid="nav-compare"]').click()
    compare_view = page.locator('[data-testid="compare-view"]')
    compare_view.wait_for(state="visible")
    for iid in filtered_ids[:2]:
        assert_institution_in_compare_view(page, iid, names[iid])


def test_t4_scn_02_11th_grade_bio_health_full_journey(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    complete_quiz_ui(
        page,
        grade_track="post-11th",
        subject_ratings={
            "biology": (5, 5),
            "chemistry": (4, 5),
            "foreign_languages": (4, 4),
            "mathematics": (3, 3),
        },
        activities=["volunteering_community", "research_olympiads"],
        budget_amount=1800,
        budget_period="monthly",
        currency="EUR",
        countries=["NL", "DE", "IE"],
        lifestyle_tags=["english-friendly"],
    )

    majors_txt = page.locator('[data-testid="recommended-majors-list"]').inner_text().lower()
    assert any(
        kw in majors_txt for kw in ("bio", "health", "med", "life", "pharma")
    )

    first_card = page.locator('[data-testid^="institution-card-"]').first
    modal = open_detail_modal_from_card(page, first_card)
    cost_sec = ensure_modal_section_visible(
        modal, "detail-cost-section", ("cost", "budget", "fee")
    )
    assert "EUR" in cost_sec.inner_text() or "€" in cost_sec.inner_text()

    sched_sec = ensure_modal_section_visible(
        modal, "detail-schedule-section", ("schedule", "timing", "requirement")
    )
    assert len(sched_sec.inner_text().strip()) > 40

    country_sec = ensure_modal_section_visible(
        modal, "detail-country-section", ("country", "visa", "living")
    )
    assert any(
        kw in country_sec.inner_text().lower()
        for kw in ("visa", "work", "health", "housing")
    )
    close_detail_modal(page)

    set_select_or_control(
        page.locator('[data-testid="results-currency-select"]').first, "GBP"
    )
    page.wait_for_timeout(150)
    updated_txt = page.locator('[data-testid^="institution-card-"]').first.inner_text()
    assert "GBP" in updated_txt or "£" in updated_txt

    page.locator('[data-testid="nav-explorer"]').click()
    page.locator('[data-testid="explorer-view"]').wait_for(state="visible")
    set_select_or_control(
        page.locator('[data-testid="explorer-track-select"]').first, "post-11th"
    )
    page.wait_for_timeout(150)
    assert page.locator('[data-testid^="explorer-card-"]').count() >= 16


def test_t4_scn_03_burnout_pivot_high_knowledge_low_enjoyment(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    complete_quiz_ui(
        page,
        grade_track="post-11th",
        subject_ratings={
            "mathematics": (5, 1),
            "physics": (5, 1),
            "computer_science": (4, 2),
            "biology": (3, 5),
            "art_design": (3, 5),
        },
        activities=["art_media", "volunteering_community"],
        budget_amount=25000,
        budget_period="annual",
        currency="USD",
    )

    results_txt = page.locator('[data-testid="results-view"]').inner_text().lower()
    assert any(
        kw in results_txt
        for kw in ("enjoyment", "burnout", "caution", "interest", "low joy")
    )

    top_majors_txt = (
        page.locator('[data-testid^="major-card-"]').first.inner_text().lower()
    )
    assert any(
        kw in top_majors_txt for kw in ("art", "design", "bio", "media", "health", "ux")
    )

    modal = open_detail_modal_from_card(
        page, page.locator('[data-testid^="institution-card-"]').first
    )
    ensure_modal_section_visible(modal, "detail-cost-section", ("cost", "budget", "fee"))
    ensure_modal_section_visible(
        modal, "detail-schedule-section", ("schedule", "timing", "requirement")
    )
    close_detail_modal(page)


def test_t4_scn_04_low_budget_tuition_free_europe_explorer(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    complete_quiz_ui(
        page,
        grade_track="post-11th",
        subject_ratings={"economics_business": (4, 4), "foreign_languages": (4, 5)},
        activities=["debate_mun"],
        budget_amount=8000,
        budget_period="annual",
        currency="EUR",
        countries=["DE", "CZ", "PL", "FR"],
        lifestyle_tags=["low-tuition"],
    )

    top_card = page.locator('[data-testid^="institution-card-"]').first
    top_txt = top_card.inner_text().upper()
    assert re.search(
        r"\b(DE|CZ|PL|FR|GERMANY|CZECHIA|CZECH|POLAND|FRANCE)\b",
        top_txt,
    )

    budget_ctrl = page.locator(
        '[data-testid="results-budget-input"], [data-testid="results-budget-slider"]'
    ).first
    set_select_or_control(budget_ctrl, "4000")
    page.wait_for_timeout(150)
    low_txt = page.locator('[data-testid="recommended-institutions-list"]').inner_text().lower()
    assert "over" in low_txt or "stretch" in low_txt

    set_select_or_control(budget_ctrl, "20000")
    page.wait_for_timeout(150)
    high_txt = page.locator('[data-testid="recommended-institutions-list"]').inner_text().lower()
    assert "within" in high_txt


def test_t4_scn_05_creative_arts_culinary_portfolio_hospitality(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    complete_quiz_ui(
        page,
        grade_track="post-11th",
        subject_ratings={
            "art_design": (4, 5),
            "foreign_languages": (4, 4),
            "literature_writing": (3, 4),
        },
        activities=["art_media", "maker_culinary"],
        budget_amount=30000,
        budget_period="annual",
        currency="CHF",
        countries=["CH", "FR", "GB"],
    )

    majors_txt = page.locator('[data-testid="recommended-majors-list"]').inner_text().lower()
    assert any(
        kw in majors_txt
        for kw in ("art", "design", "media", "culinar", "hospital", "architect", "ux")
    )

    modal = open_detail_modal_from_card(
        page, page.locator('[data-testid^="institution-card-"]').first
    )
    cost_sec = ensure_modal_section_visible(
        modal, "detail-cost-section", ("cost", "budget", "fee")
    )
    assert "CHF" in cost_sec.inner_text()
    sched_sec = ensure_modal_section_visible(
        modal, "detail-schedule-section", ("schedule", "timing", "requirement")
    )
    assert len(sched_sec.inner_text().strip()) > 40
    close_detail_modal(page)


def test_t4_scn_06_preset_load_edit_budget_compare_persistence(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="preset-9th"]').first.click()
    wait_for_preset_transition(page)
    if not page.locator('[data-testid="quiz-step-1"]').is_visible():
        page.locator('[data-testid="nav-quiz"]').click()
        page.locator('[data-testid="quiz-step-1"]').wait_for(state="visible")
    for _ in range(3):
        page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-4"]').wait_for(state="visible")
    fill_budget_step(page, 28000, "annual", "CAD")
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-5"]').wait_for(state="visible")
    page.locator('[data-testid="quiz-submit-btn"]').click()
    page.locator('[data-testid="results-view"]').wait_for(state="visible")

    ids = collect_card_ids(page, "institution-card-")[:3]
    assert len(ids) == 3
    names: dict[str, str | None] = {}
    for iid in ids:
        names[iid] = extract_card_heading(
            page.locator(f'[data-testid="institution-card-{iid}"]').first
        )
        page.locator(f'[data-testid="shortlist-toggle-{iid}"]').first.click()

    page.locator('[data-testid="nav-compare"]').click()
    page.locator('[data-testid="compare-view"]').wait_for(state="visible")
    for iid in ids:
        assert_institution_in_compare_view(page, iid, names[iid])

    page.reload(wait_until="domcontentloaded")
    page.locator('[data-testid="nav-compare"]').wait_for(state="visible")
    page.locator('[data-testid="nav-compare"]').click()
    page.locator('[data-testid="compare-view"]').wait_for(state="visible")

    inline_toggle = page.locator(
        f'[data-testid="compare-view"] [data-testid="shortlist-toggle-{ids[0]}"]'
    )
    if inline_toggle.count() > 0:
        inline_toggle.first.click()
    else:
        page.locator('[data-testid="nav-explorer"]').click()
        page.locator(f'[data-testid="shortlist-toggle-{ids[0]}"]').first.click()
        page.locator('[data-testid="nav-compare"]').click()
        page.locator('[data-testid="compare-view"]').wait_for(state="visible")

    assert_institution_not_in_compare_view(page, ids[0], names[ids[0]])
    assert_institution_in_compare_view(page, ids[1], names[ids[1]])


def test_t4_scn_07_zero_match_recovery_and_live_currency_switches(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="nav-explorer"]').click()
    page.locator('[data-testid="explorer-view"]').wait_for(state="visible")

    set_select_or_control(
        page.locator('[data-testid="explorer-track-select"]').first, "post-9th"
    )
    set_select_or_control(
        page.locator('[data-testid="explorer-country-select"]').first, "CH"
    )
    set_select_or_control(
        page.locator('[data-testid="explorer-max-budget"]').first, "1"
    )
    page.locator('[data-testid="explorer-search-input"]').fill("nonexistent_xyz")
    page.wait_for_timeout(150)

    assert page.locator('[data-testid^="explorer-card-"]').count() == 0
    page.locator('[data-testid="explorer-reset-btn"]').click()
    page.wait_for_timeout(150)
    assert page.locator('[data-testid^="explorer-card-"]').count() >= 28

    cur_sel = page.locator('[data-testid="explorer-currency-select"]').first
    for cur in ("USD", "JPY", "PLN", "EUR"):
        set_select_or_control(cur_sel, cur)
        page.wait_for_timeout(120)
        card_txt = page.locator('[data-testid^="explorer-card-"]').first.inner_text()
        assert (
            cur in card_txt
            or (cur == "EUR" and "€" in card_txt)
            or (cur == "JPY" and "¥" in card_txt)
            or (cur == "USD" and "$" in card_txt)
        )

    modal = open_detail_modal_from_card(
        page, page.locator('[data-testid^="explorer-card-"]').first
    )
    cost_sec = ensure_modal_section_visible(
        modal, "detail-cost-section", ("cost", "budget", "fee")
    )
    assert "EUR" in cost_sec.inner_text() or "€" in cost_sec.inner_text()
    close_detail_modal(page)


def test_t4_scn_08_offline_and_blocked_external_network_fallback(
    page: Page,
    server_url: str,
    browser: Browser,
    isolated_server: Callable[
        [dict[str, str] | None], contextlib.AbstractContextManager[str]
    ],
    fault_upstream_factory: Callable[
        [Any, float], contextlib.AbstractContextManager[Any]
    ],
) -> None:
    blocked_urls = install_external_block_guard(page)
    open_app(page, server_url)
    assert page.locator('[data-testid="data-freshness-badge"]').is_visible()
    complete_quiz_ui(page, grade_track="post-9th", countries=["DE"])

    modal = open_detail_modal_from_card(
        page, page.locator('[data-testid^="institution-card-"]').first
    )
    ensure_modal_section_visible(modal, "detail-cost-section", ("cost", "budget", "fee"))
    ensure_modal_section_visible(
        modal, "detail-schedule-section", ("schedule", "timing", "requirement")
    )
    ensure_modal_section_visible(
        modal, "detail-country-section", ("country", "visa", "living")
    )
    close_detail_modal(page)

    page.locator('[data-testid="nav-explorer"]').click()
    set_select_or_control(
        page.locator('[data-testid="explorer-country-select"]').first, "DE"
    )
    page.wait_for_timeout(150)
    assert page.locator('[data-testid^="explorer-card-"]').count() >= 1
    assert blocked_urls == []

    # Secondary isolated browser verification with UF_OFFLINE_MODE=0 & upstream HTTP 500
    with fault_upstream_factory("http_500", 4.5) as fault:
        env = {
            "UF_OFFLINE_MODE": "0",
            "HTTP_PROXY": fault.url,
            "HTTPS_PROXY": fault.url,
            "http_proxy": fault.url,
            "https_proxy": fault.url,
            "NO_PROXY": "127.0.0.1,localhost",
            "no_proxy": "127.0.0.1,localhost",
        }
        with isolated_server(env) as isolated_url:
            ctx2 = browser.new_context(
                viewport={"width": 1280, "height": 800},
                base_url=isolated_url,
            )
            page2 = ctx2.new_page()
            monitor2 = BrowserErrorMonitor(
                allow_external_request_failures=False, app_origin=isolated_url
            )
            monitor2.attach(page2)
            try:
                blocked2 = install_external_block_guard(page2)
                open_app(page2, isolated_url)
                assert page2.locator('[data-testid="data-freshness-badge"]').is_visible()
                page2.locator('[data-testid="nav-explorer"]').click()
                assert page2.locator('[data-testid^="explorer-card-"]').count() >= 28
                assert blocked2 == []
                monitor2.assert_clean()
            finally:
                ctx2.close()
