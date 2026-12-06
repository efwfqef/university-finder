from __future__ import annotations

import contextlib
from collections.abc import Callable
from typing import Any

import httpx
from playwright.sync_api import Page
from tests.e2e._helpers import (
    VALID_FRESHNESS,
    assert_institution_in_compare_view,
    build_quiz_payload,
    close_detail_modal,
    collect_card_ids,
    complete_quiz_ui,
    ensure_modal_section_visible,
    extract_card_heading,
    extract_institution_country_code,
    extract_institution_id,
    extract_institution_track,
    extract_languages_from_options,
    extract_major_id,
    extract_major_name,
    extract_schedule,
    flatten_strings,
    open_app,
    open_detail_modal_from_card,
    set_select_or_control,
    set_subject_rating,
    set_toggle,
    verify_cost_summary,
    verify_schedule_details,
    wait_for_preset_transition,
)


def test_t3_pw_01_post_9th_jpy_monthly(api_client: httpx.Client) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-9th",
            budget_amount=250_000,
            budget_period="monthly",
            currency="JPY",
        ),
    )
    assert resp.status_code == 200
    data = resp.json()
    jpy_rate = float(data["fx_rates"]["JPY"])
    expected_usd = round(3_000_000.0 / jpy_rate, 2)
    assert abs(float(data["normalized_annual_budget_usd"]) - expected_usd) <= 1.0
    assert len(data["recommended_institutions"]) >= 1
    for m in data["recommended_institutions"]:
        assert extract_institution_track(m["institution"]) == "post-9th"
        verify_cost_summary(m["cost_summary"], expected_currency="JPY", tolerance=1.0)


def test_t3_pw_02_post_11th_eur_annual_12000(api_client: httpx.Client) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-11th",
            budget_amount=12_000,
            budget_period="annual",
            currency="EUR",
        ),
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["display_currency"] == "EUR"
    insts = data["recommended_institutions"]
    assert len(insts) >= 1
    for m in insts:
        assert extract_institution_track(m["institution"]) == "post-11th"
        verify_cost_summary(m["cost_summary"], expected_currency="EUR", tolerance=0.05)


def test_t3_pw_03_post_9th_chf_monthly(api_client: httpx.Client) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-9th",
            budget_amount=1800,
            budget_period="monthly",
            currency="CHF",
        ),
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["display_currency"] == "CHF"
    for m in data["recommended_institutions"]:
        assert extract_institution_track(m["institution"]) == "post-9th"
        verify_cost_summary(m["cost_summary"], expected_currency="CHF", tolerance=0.05)


def test_t3_pw_04_post_11th_krw_annual(api_client: httpx.Client) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-11th",
            budget_amount=22_000_000,
            budget_period="annual",
            currency="KRW",
        ),
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["display_currency"] == "KRW"
    for m in data["recommended_institutions"]:
        assert extract_institution_track(m["institution"]) == "post-11th"
        verify_cost_summary(m["cost_summary"], expected_currency="KRW", tolerance=1.0)


def test_t3_pw_05_core_fit_stem_matching_vs_disjoint_activity(
    api_client: httpx.Client,
) -> None:
    base_subjects = {"computer_science": (5, 5), "mathematics": (5, 5)}
    matched = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-11th",
            subject_overrides=base_subjects,
            preferred_activities=["robotics_coding"],
        ),
    ).json()
    disjoint = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-11th",
            subject_overrides=base_subjects,
            preferred_activities=["maker_culinary"],
        ),
    ).json()

    def _cs_score(data: dict[str, Any]) -> float:
        for m in data["recommended_majors"]:
            txt = (extract_major_id(m) + " " + extract_major_name(m)).lower()
            if "computer" in txt or "software" in txt or "robot" in txt:
                return float(m["score"])
        raise AssertionError("No CS/Robotics major found")

    assert _cs_score(matched) > _cs_score(disjoint)


def test_t3_pw_06_growth_passion_art_vs_burnout_math(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-11th",
            subject_overrides={"art_design": (2, 5), "mathematics": (5, 1)},
            preferred_activities=["art_media", "research_olympiads"],
        ),
    )
    assert resp.status_code == 200
    data = resp.json()
    top_text = flatten_strings(data["recommended_majors"][:3]).lower()
    assert any(kw in top_text for kw in ("art", "design", "media", "ux"))
    all_notes = flatten_strings(data).lower()
    assert any(kw in all_notes for kw in ("enjoyment", "burnout", "low joy", "interest"))


def test_t3_pw_07_prerequisite_gap_bio_chem_with_volunteering(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-11th",
            subject_overrides={
                "chemistry": (1, 1),
                "biology": (1, 2),
                "history_social": (4, 5),
            },
            preferred_activities=["volunteering_community"],
        ),
    )
    assert resp.status_code == 200
    data = resp.json()
    top_id = extract_major_id(data["recommended_majors"][0]).lower()
    assert "med" not in top_id and "biochem" not in top_id


def test_t3_pw_08_strict_de_nl_english_low_tuition(
    api_client: httpx.Client,
) -> None:
    opts = api_client.get("/api/quiz/options").json()
    langs = extract_languages_from_options(opts)
    en_lang = next((x for x in langs if "en" in x.lower()), langs[0])

    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-11th",
            preferred_countries=["DE", "NL"],
            preferred_languages=[en_lang],
            lifestyle_tags=["low-tuition"],
            strict_country_filter=True,
        ),
    )
    assert resp.status_code == 200
    insts = resp.json()["recommended_institutions"]
    assert len(insts) >= 1
    for item in insts:
        assert extract_institution_country_code(item) in {"DE", "NL"}


def test_t3_pw_09_soft_us_with_low_tuition_modest_budget(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-11th",
            budget_amount=15000,
            currency="USD",
            preferred_countries=["US"],
            lifestyle_tags=["low-tuition", "part-time-work-friendly"],
            strict_country_filter=False,
        ),
    )
    assert resp.status_code == 200
    insts = resp.json()["recommended_institutions"]
    countries = [extract_institution_country_code(x) for x in insts]
    assert len(set(countries)) >= 2
    assert any(x["cost_summary"]["budget_fit"] == "within_budget" for x in insts)


def test_t3_pw_10_max_budget_filter_only_gbp_monthly(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-11th",
            budget_amount=1500,
            budget_period="monthly",
            currency="GBP",
            max_budget_filter_only=True,
        ),
    )
    assert resp.status_code == 200
    for item in resp.json()["recommended_institutions"]:
        verify_cost_summary(item["cost_summary"], expected_currency="GBP", tolerance=0.05)
        assert item["cost_summary"]["budget_fit"] != "over_budget"


def test_t3_pw_11_explorer_api_post_9th_jp_jpy_budget(
    api_client: httpx.Client,
) -> None:
    resp = api_client.get(
        "/api/institutions",
        params={
            "grade_track": "post-9th",
            "country": "JP",
            "currency": "JPY",
            "max_budget": 4_000_000,
            "budget_period": "annual",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["currency"] == "JPY"
    for item in data["items"]:
        assert extract_institution_track(item["institution"]) == "post-9th"
        assert extract_institution_country_code(item) == "JP"
        verify_cost_summary(item["cost_summary"], expected_currency="JPY", tolerance=1.0)
        assert float(item["cost_summary"]["display"]["annual_total"]) <= 4_000_000.0


def test_t3_pw_12_explorer_api_post_11th_entrepreneurship_tech_hub(
    api_client: httpx.Client,
) -> None:
    resp = api_client.get(
        "/api/institutions",
        params={
            "grade_track": "post-11th",
            "activity": "entrepreneurship",
            "lifestyle": "tech-hub",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 1
    for item in data["items"]:
        assert extract_institution_track(item["institution"]) == "post-11th"
        assert "tech-hub" in flatten_strings(item["institution"]).lower()


def test_t3_pw_13_ui_quiz_live_filter_eur_modal_compare(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    complete_quiz_ui(
        page,
        grade_track="post-9th",
        budget_amount=60000,
        currency="USD",
    )
    set_select_or_control(
        page.locator('[data-testid="results-currency-select"]').first, "EUR"
    )
    set_toggle(
        page.locator('[data-testid="results-within-budget-only"]').first, True
    )
    page.wait_for_timeout(150)

    card_ids = collect_card_ids(page, "institution-card-")
    assert len(card_ids) >= 1
    modal = open_detail_modal_from_card(
        page, page.locator(f'[data-testid="institution-card-{card_ids[0]}"]').first
    )
    cost_sec = ensure_modal_section_visible(
        modal, "detail-cost-section", ("cost", "budget", "fee")
    )
    assert "EUR" in cost_sec.inner_text() or "€" in cost_sec.inner_text()
    sched_sec = ensure_modal_section_visible(
        modal, "detail-schedule-section", ("schedule", "timing", "requirement")
    )
    assert any(
        kw in sched_sec.inner_text().lower()
        for kw in ("guardian", "age", "minor", "parent")
    )
    close_detail_modal(page)

    page.locator(f'[data-testid="shortlist-toggle-{card_ids[0]}"]').first.click()
    page.locator('[data-testid="nav-compare"]').click()
    compare_view = page.locator('[data-testid="compare-view"]')
    compare_view.wait_for(state="visible")
    assert "EUR" in compare_view.inner_text() or "€" in compare_view.inner_text()


def test_t3_pw_14_ui_quiz_vs_explorer_independence_ca_cad(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    complete_quiz_ui(
        page, grade_track="post-11th", budget_amount=40000, currency="CAD"
    )
    page.locator('[data-testid="nav-explorer"]').click()
    page.locator('[data-testid="explorer-view"]').wait_for(state="visible")

    set_select_or_control(
        page.locator('[data-testid="explorer-country-select"]').first, "CA"
    )
    set_select_or_control(
        page.locator('[data-testid="explorer-currency-select"]').first, "CAD"
    )
    page.wait_for_timeout(150)

    cards = page.locator('[data-testid^="explorer-card-"]')
    assert cards.count() >= 1
    modal = open_detail_modal_from_card(page, cards.first)
    cost_sec = ensure_modal_section_visible(
        modal, "detail-cost-section", ("cost", "budget", "fee")
    )
    assert "CAD" in cost_sec.inner_text() or "$" in cost_sec.inner_text()
    country_sec = ensure_modal_section_visible(
        modal, "detail-country-section", ("country", "visa", "living")
    )
    country_txt = country_sec.inner_text().lower()
    assert "canada" in country_txt or "work" in country_txt
    close_detail_modal(page)


def test_t3_pw_15_offline_pln_detail_both_tracks(
    api_client: httpx.Client,
) -> None:
    for track in ("post-9th", "post-11th"):
        iid = extract_institution_id(
            api_client.get("/api/institutions", params={"grade_track": track})
            .json()["items"][0]["institution"]
        )
        detail = api_client.get(
            f"/api/institutions/{iid}", params={"currency": "PLN"}
        ).json()
        assert detail["enrichment"]["data_freshness"] == "builtin_fallback"
        verify_cost_summary(detail["cost_summary"], expected_currency="PLN", tolerance=0.05)
        verify_schedule_details(extract_schedule(detail["institution"]))


def test_t3_pw_16_upstream_500_czk_monthly_recommendations_fallback(
    isolated_server: Callable[
        [dict[str, str] | None], contextlib.AbstractContextManager[str]
    ],
    fault_upstream_factory: Callable[
        [Any, float], contextlib.AbstractContextManager[Any]
    ],
) -> None:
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
        with (
            isolated_server(env) as url,
            httpx.Client(base_url=url, timeout=12.0, trust_env=False) as client,
        ):
            resp = client.post(
                "/api/recommendations",
                json=build_quiz_payload(
                    grade_track="post-11th",
                    budget_amount=30000,
                    budget_period="monthly",
                    currency="CZK",
                ),
            )
            assert resp.status_code == 200
            data = resp.json()
            assert data["data_freshness"] in VALID_FRESHNESS
            assert data["display_currency"] == "CZK"
            for m in data["recommended_institutions"]:
                verify_cost_summary(
                    m["cost_summary"], expected_currency="CZK", tolerance=0.05
                )


def test_t3_pw_17_ui_preset_9th_edit_burnout_bookmark_compare(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="preset-9th"]').first.click()
    wait_for_preset_transition(page)
    if not page.locator('[data-testid="quiz-step-1"]').is_visible():
        page.locator('[data-testid="nav-quiz"]').click()
        page.locator('[data-testid="quiz-step-1"]').wait_for(state="visible")

    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-2"]').wait_for(state="visible")
    set_subject_rating(page, "mathematics", 5, 1)
    for _ in range(3):
        page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-submit-btn"]').click()
    page.locator('[data-testid="results-view"]').wait_for(state="visible")

    res_text = page.locator('[data-testid="results-view"]').inner_text().lower()
    assert any(
        kw in res_text for kw in ("enjoyment", "burnout", "caution", "interest")
    )

    ids = collect_card_ids(page, "institution-card-")[:2]
    assert len(ids) == 2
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


def test_t3_pw_18_ui_explorer_all_filters_then_reset(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="nav-explorer"]').click()
    page.locator('[data-testid="explorer-view"]').wait_for(state="visible")

    set_select_or_control(
        page.locator('[data-testid="explorer-track-select"]').first, "post-11th"
    )
    set_select_or_control(
        page.locator('[data-testid="explorer-country-select"]').first, "GB"
    )
    set_select_or_control(
        page.locator('[data-testid="explorer-currency-select"]').first, "GBP"
    )
    set_select_or_control(
        page.locator('[data-testid="explorer-max-budget"]').first, "90000"
    )
    set_select_or_control(
        page.locator('[data-testid="explorer-activity-select"]').first, "debate_mun"
    )
    page.locator('[data-testid="explorer-search-input"]').fill("a")
    page.wait_for_timeout(150)

    filtered = page.locator('[data-testid^="explorer-card-"]').count()
    assert filtered < 28

    page.locator('[data-testid="explorer-reset-btn"]').click()
    page.wait_for_timeout(150)
    assert page.locator('[data-testid^="explorer-card-"]').count() >= 28
