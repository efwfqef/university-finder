from __future__ import annotations

import contextlib
import re
import time
from collections.abc import Callable
from typing import Any

import httpx
from playwright.sync_api import Page
from tests.e2e._helpers import (
    ACTIVITY_IDS,
    VALID_FRESHNESS,
    assert_institution_in_compare_view,
    build_quiz_payload,
    close_detail_modal,
    collect_card_ids,
    complete_quiz_ui,
    extract_card_heading,
    extract_country_code,
    extract_institution_country_code,
    extract_institution_id,
    extract_institution_track,
    extract_major_id,
    extract_major_name,
    extract_schedule,
    fill_budget_step,
    flatten_strings,
    install_external_block_guard,
    is_institution_in_compare_view,
    is_toggle_active,
    open_app,
    open_detail_modal_from_card,
    select_country_toggle,
    select_grade_track,
    set_select_or_control,
    set_toggle,
    verify_cost_summary,
    verify_schedule_details,
    wait_for_preset_transition,
)

# ---------------------------------------------------------------------------
# F1: Dual Grade-Track Institution Catalog Boundaries (5 tests)
# ---------------------------------------------------------------------------


def test_t2_f1_01_api_invalid_grade_track_rejected(
    api_client: httpx.Client,
) -> None:
    resp = api_client.get("/api/institutions", params={"grade_track": "post-10th"})
    assert resp.status_code in {400, 422}


def test_t2_f1_02_api_nonexistent_institution_404(
    api_client: httpx.Client,
) -> None:
    resp = api_client.get("/api/institutions/nonexistent-inst-99999")
    assert resp.status_code == 404
    body = resp.json()
    assert "detail" in body or "error" in body or "message" in body


def test_t2_f1_03_api_script_tag_institution_id_safe(
    api_client: httpx.Client,
) -> None:
    resp = api_client.get("/api/institutions/%3Cscript%3Ealert(1)%3C%2Fscript%3E")
    assert resp.status_code in {404, 422}
    assert "<script>" not in resp.text


def test_t2_f1_04_api_huge_budget_still_enforces_track_gate(
    api_client: httpx.Client,
) -> None:
    resp = api_client.get(
        "/api/institutions",
        params={"grade_track": "post-9th", "max_budget": 999_999_999},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 12
    assert all(
        extract_institution_track(item["institution"]) == "post-9th"
        for item in data["items"]
    )


def test_t2_f1_05_api_all_institution_ids_unique_and_resolvable(
    api_client: httpx.Client,
) -> None:
    items = api_client.get("/api/institutions").json()["items"]
    ids = [extract_institution_id(item["institution"]) for item in items]
    assert len(ids) == len(set(ids))
    for iid in ids:
        detail = api_client.get(f"/api/institutions/{iid}")
        assert detail.status_code == 200, f"Detail failed for {iid}"


# ---------------------------------------------------------------------------
# F2: Global Country Profiles Boundaries (5 tests)
# ---------------------------------------------------------------------------


def test_t2_f2_01_api_unknown_country_filter_graceful(
    api_client: httpx.Client,
) -> None:
    resp = api_client.get("/api/institutions", params={"country": "ZZ"})
    assert resp.status_code in {200, 422}
    if resp.status_code == 200:
        data = resp.json()
        assert data["total"] == 0
        assert data["items"] == []


def test_t2_f2_02_api_lowercase_country_code_handled_safely(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            preferred_countries=["de"], strict_country_filter=True
        ),
    )
    assert resp.status_code in {200, 422}
    if resp.status_code == 200:
        for item in resp.json()["recommended_institutions"]:
            assert extract_institution_country_code(item) == "DE"


def test_t2_f2_03_api_all_14_countries_have_rich_practical_details(
    api_client: httpx.Client,
) -> None:
    countries = api_client.get("/api/countries").json()["items"]
    assert len(countries) >= 14
    for c in countries:
        txt = flatten_strings(c)
        assert len(txt) >= 100


def test_t2_f2_04_api_strict_country_ch_both_tracks(
    api_client: httpx.Client,
) -> None:
    for track in ("post-9th", "post-11th"):
        resp = api_client.post(
            "/api/recommendations",
            json=build_quiz_payload(
                grade_track=track,
                preferred_countries=["CH"],
                strict_country_filter=True,
            ),
        )
        assert resp.status_code == 200
        insts = resp.json()["recommended_institutions"]
        for item in insts:
            assert extract_institution_country_code(item) == "CH"


def test_t2_f2_05_api_country_local_currency_codes_authentic(
    api_client: httpx.Client,
) -> None:
    expected = {
        "JP": "JPY",
        "KR": "KRW",
        "CH": "CHF",
        "CZ": "CZK",
        "PL": "PLN",
    }
    countries = api_client.get("/api/countries").json()["items"]
    by_code = {extract_country_code(c): c for c in countries}
    for code, cur in expected.items():
        assert code in by_code
        assert cur in flatten_strings(by_code[code])


# ---------------------------------------------------------------------------
# F3: Major & Profession Catalog Boundaries (5 tests)
# ---------------------------------------------------------------------------


def test_t2_f3_01_api_unknown_major_filter_returns_empty(
    api_client: httpx.Client,
) -> None:
    resp = api_client.get(
        "/api/institutions", params={"major_id": "nonexistent_major_xyz"}
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 0
    assert data["items"] == []


def test_t2_f3_02_api_empty_subject_ratings_handled(
    api_client: httpx.Client,
) -> None:
    payload = build_quiz_payload()
    payload["subject_ratings"] = []
    resp = api_client.post("/api/recommendations", json=payload)
    assert resp.status_code in {200, 422}
    if resp.status_code == 200:
        data = resp.json()
        assert len(data["recommended_majors"]) >= 1
        for m in data["recommended_majors"]:
            assert 0.0 <= float(m["score"]) <= 100.0


def test_t2_f3_03_api_catalog_contains_at_least_18_distinct_majors(
    api_client: httpx.Client,
) -> None:
    items = api_client.get("/api/institutions").json()["items"]
    major_ids: set[str] = set()
    for item in items:
        for m in item["matching_majors"]:
            major_ids.add(extract_major_id(m))
    assert len(major_ids) >= 18


def test_t2_f3_04_api_biology_rating_monotonic_score_increase(
    api_client: httpx.Client,
) -> None:
    low_bio = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-11th", subject_overrides={"biology": (1, 1)}
        ),
    ).json()
    high_bio = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-11th", subject_overrides={"biology": (5, 5)}
        ),
    ).json()

    def _bio_score(data: dict[str, Any]) -> float:
        for m in data["recommended_majors"]:
            if "bio" in extract_major_id(m).lower() or "bio" in extract_major_name(m).lower():
                return float(m["score"])
        raise AssertionError("No biology-related major found")

    assert _bio_score(high_bio) > _bio_score(low_bio)


def test_t2_f3_05_api_top_majors_subset_of_institution_majors(
    api_client: httpx.Client,
) -> None:
    rec = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(grade_track="post-11th"),
    ).json()
    for inst_match in rec["recommended_institutions"][:5]:
        iid = extract_institution_id(inst_match["institution"])
        detail = api_client.get(f"/api/institutions/{iid}").json()
        offered = {extract_major_id(m) for m in detail["majors"]}
        top = {extract_major_id(m) for m in inst_match["top_majors"]}
        assert top.issubset(offered)


# ---------------------------------------------------------------------------
# F4: Quiz Step 1 Track Boundaries (5 tests)
# ---------------------------------------------------------------------------


def test_t2_f4_01_api_missing_grade_track_422(api_client: httpx.Client) -> None:
    payload = build_quiz_payload()
    del payload["grade_track"]
    resp = api_client.post("/api/recommendations", json=payload)
    assert resp.status_code == 422


def test_t2_f4_02_api_invalid_grade_track_422(api_client: httpx.Client) -> None:
    for bad in ("post-10th", ""):
        resp = api_client.post(
            "/api/recommendations", json=build_quiz_payload(grade_track=bad)
        )
        assert resp.status_code == 422


def test_t2_f4_03_ui_step1_blocks_or_disables_when_unselected(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="start-quiz-btn"]').click()
    page.locator('[data-testid="quiz-step-1"]').wait_for(state="visible")

    t9 = page.locator('[data-testid="track-post-9th"]').first
    t11 = page.locator('[data-testid="track-post-11th"]').first
    next_btn = page.locator('[data-testid="quiz-next-btn"]').first
    assert not is_toggle_active(t9) and not is_toggle_active(t11), (
        "Expected neither grade track selected initially"
    )
    if next_btn.is_disabled():
        assert next_btn.is_disabled()
    else:
        next_btn.click()
        page.wait_for_timeout(150)
        assert page.locator('[data-testid="quiz-step-1"]').is_visible()
        assert not page.locator('[data-testid="quiz-step-2"]').is_visible()


def test_t2_f4_04_ui_switch_track_post_9th_to_post_11th_refreshes_results(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    complete_quiz_ui(page, grade_track="post-9th")
    ids_9 = set(collect_card_ids(page, "institution-card-"))
    assert len(ids_9) >= 1

    page.locator('[data-testid="nav-quiz"]').click()
    page.locator('[data-testid="quiz-step-1"]').wait_for(state="visible")
    select_grade_track(page, "post-11th")
    for _ in range(4):
        page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-submit-btn"]').click()
    page.locator('[data-testid="results-view"]').wait_for(state="visible")

    ids_11 = set(collect_card_ids(page, "institution-card-"))
    assert len(ids_11) >= 1
    assert ids_9.isdisjoint(ids_11)


def test_t2_f4_05_ui_rapid_track_toggle_final_state_wins(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="start-quiz-btn"]').click()
    page.locator('[data-testid="quiz-step-1"]').wait_for(state="visible")
    select_grade_track(page, "post-9th")
    select_grade_track(page, "post-9th")
    select_grade_track(page, "post-11th")
    assert is_toggle_active(page.locator('[data-testid="track-post-11th"]').first)
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-2"]').wait_for(state="visible")


# ---------------------------------------------------------------------------
# F5: Subject Knowledge & Enjoyment Matrix Boundaries (6 tests)
# ---------------------------------------------------------------------------


def test_t2_f5_01_api_all_subjects_min_1_1_valid_and_cautioned(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(default_knowledge=1, default_enjoyment=1),
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["recommended_majors"]) >= 1
    assert len(data["recommended_institutions"]) >= 1
    for m in data["recommended_majors"]:
        assert 0.0 <= float(m["score"]) <= 100.0
    notes = flatten_strings(data).lower()
    assert any(
        kw in notes
        for kw in ("caution", "gap", "prerequisit", "explor", "foundat", "support")
    )


def test_t2_f5_02_api_all_subjects_max_5_5_valid(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(default_knowledge=5, default_enjoyment=5),
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["profile_summary"]["dominant_quadrant_subjects"]
    for m in data["recommended_majors"]:
        assert 0.0 <= float(m["score"]) <= 100.0
    for inst in data["recommended_institutions"]:
        assert 0.0 <= float(inst["score"]) <= 100.0


def test_t2_f5_03_api_burnout_profile_pivots_to_high_enjoyment(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-11th",
            subject_overrides={
                "mathematics": (5, 1),
                "physics": (5, 1),
                "computer_science": (4, 2),
                "biology": (3, 5),
                "art_design": (3, 5),
            },
        ),
    )
    assert resp.status_code == 200
    data = resp.json()
    top_text = flatten_strings(data["recommended_majors"][:3]).lower()
    assert any(kw in top_text for kw in ("bio", "art", "design", "health", "media"))
    notes = flatten_strings(data).lower()
    assert any(kw in notes for kw in ("burnout", "enjoyment", "low joy", "interest"))


def test_t2_f5_04_api_out_of_range_subject_ratings_422(
    api_client: httpx.Client,
) -> None:
    for k_val, e_val in ((0, 3), (6, 3), (3, 0), (3, 6)):
        resp = api_client.post(
            "/api/recommendations",
            json=build_quiz_payload(subject_overrides={"mathematics": (k_val, e_val)}),
        )
        assert resp.status_code == 422


def test_t2_f5_05_api_invalid_subject_id_422(api_client: httpx.Client) -> None:
    payload = build_quiz_payload()
    payload["subject_ratings"][0]["subject_id"] = "astrology"
    resp = api_client.post("/api/recommendations", json=payload)
    assert resp.status_code == 422


def test_t2_f5_06_ui_partial_subject_edit_submits_cleanly(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    complete_quiz_ui(
        page,
        grade_track="post-9th",
        subject_ratings={"art_design": (1, 5)},
    )
    assert page.locator('[data-testid^="major-card-"]').count() >= 1
    assert page.locator('[data-testid^="institution-card-"]').count() >= 1


# ---------------------------------------------------------------------------
# F6: Extracurricular Activities Picker Boundaries (5 tests)
# ---------------------------------------------------------------------------


def test_t2_f6_01_api_zero_activities_no_divide_by_zero(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(preferred_activities=[]),
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["recommended_majors"]) >= 1
    assert len(data["recommended_institutions"]) >= 1


def test_t2_f6_02_api_all_12_activities_scores_bounded(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(preferred_activities=list(ACTIVITY_IDS)),
    )
    assert resp.status_code == 200
    data = resp.json()
    for m in data["recommended_majors"]:
        assert 0.0 <= float(m["score"]) <= 100.0
    for inst in data["recommended_institutions"]:
        assert 0.0 <= float(inst["score"]) <= 100.0


def test_t2_f6_03_api_invalid_activity_id_422(api_client: httpx.Client) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(preferred_activities=["skydiving_invalid"]),
    )
    assert resp.status_code == 422


def test_t2_f6_04_api_duplicate_activities_deduplicated_or_422(
    api_client: httpx.Client,
) -> None:
    single = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(preferred_activities=["robotics_coding"]),
    )
    dup = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            preferred_activities=["robotics_coding", "robotics_coding"]
        ),
    )
    assert dup.status_code in {200, 422}
    if dup.status_code == 200:
        assert (
            dup.json()["recommended_majors"][0]["score"]
            == single.json()["recommended_majors"][0]["score"]
        )


def test_t2_f6_05_ui_activity_toggle_on_then_off_matches_empty(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="start-quiz-btn"]').click()
    select_grade_track(page, "post-9th")
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-3"]').wait_for(state="visible")
    rob = page.locator('[data-testid="activity-robotics_coding"]').first
    set_toggle(rob, True)
    assert is_toggle_active(rob)
    set_toggle(rob, False)
    assert not is_toggle_active(rob)
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-4"]').wait_for(state="visible")
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-5"]').wait_for(state="visible")
    page.locator('[data-testid="quiz-submit-btn"]').click()
    page.locator('[data-testid="results-view"]').wait_for(state="visible")


# ---------------------------------------------------------------------------
# F7: Budget & Currency Input Boundaries (6 tests)
# ---------------------------------------------------------------------------


def test_t2_f7_01_api_zero_budget_handled_without_div_zero(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            budget_amount=0, budget_period="annual", currency="USD"
        ),
    )
    assert resp.status_code == 200
    data = resp.json()
    assert float(data["normalized_annual_budget_usd"]) == 0.0
    for inst in data["recommended_institutions"]:
        if float(inst["cost_summary"]["annual_usd"]["annual_total"]) > 0.0:
            assert inst["cost_summary"]["budget_fit"] == "over_budget"


def test_t2_f7_02_api_negative_budget_422(api_client: httpx.Client) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(budget_amount=-500),
    )
    assert resp.status_code == 422


def test_t2_f7_03_api_invalid_period_and_currency_422(
    api_client: httpx.Client,
) -> None:
    bad_period = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(budget_period="weekly"),
    )
    bad_currency = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(currency="BTC"),
    )
    assert bad_period.status_code == 422
    assert bad_currency.status_code == 422


def test_t2_f7_04_api_extreme_large_budget_all_within(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(budget_amount=10_000_000, currency="USD"),
    )
    assert resp.status_code == 200
    for inst in resp.json()["recommended_institutions"]:
        cs = inst["cost_summary"]
        assert cs["budget_fit"] == "within_budget"
        assert float(cs["budget_delta_display"]) > 0.0


def test_t2_f7_05_api_extreme_currency_precision_monthly_and_annual(
    api_client: httpx.Client,
) -> None:
    cases = [
        ("JPY", 3_500_000.0),
        ("KRW", 30_000_000.0),
        ("CHF", 25_000.0),
        ("CZK", 450_000.0),
        ("PLN", 80_000.0),
    ]
    for cur, annual_amt in cases:
        r_ann = api_client.post(
            "/api/recommendations",
            json=build_quiz_payload(
                budget_amount=annual_amt, budget_period="annual", currency=cur
            ),
        )
        r_mon = api_client.post(
            "/api/recommendations",
            json=build_quiz_payload(
                budget_amount=annual_amt / 12.0,
                budget_period="monthly",
                currency=cur,
            ),
        )
        assert r_ann.status_code == 200
        assert r_mon.status_code == 200
        d_ann = r_ann.json()
        d_mon = r_mon.json()
        assert (
            abs(
                float(d_ann["normalized_annual_budget_usd"])
                - float(d_mon["normalized_annual_budget_usd"])
            )
            <= 1.0
        )
        for m in d_ann["recommended_institutions"]:
            verify_cost_summary(m["cost_summary"], expected_currency=cur, tolerance=0.05)


def test_t2_f7_06_ui_negative_budget_rejected_or_clamped(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="start-quiz-btn"]').click()
    select_grade_track(page, "post-9th")
    for _ in range(3):
        page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-4"]').wait_for(state="visible")
    inp = page.locator('[data-testid="budget-amount-input"]').first
    next_btn = page.locator('[data-testid="quiz-next-btn"]').first

    # 1. Non-numeric "abc" input must be rejected by numeric control, blocked, or clamped >= 0
    inp.fill("")
    inp.press_sequentially("abc")
    inp.dispatch_event("input")
    inp.dispatch_event("change")
    val_abc = inp.input_value().strip()
    if val_abc and not val_abc.replace(".", "", 1).isdigit():
        if next_btn.is_enabled():
            next_btn.click()
            page.wait_for_timeout(150)
        assert page.locator('[data-testid="quiz-step-4"]').is_visible()
        assert not page.locator('[data-testid="quiz-step-5"]').is_visible()

    # 2. Negative "-100" input must either block advancing on quiz-step-4 or clamp >= 0
    inp.fill("-100")
    inp.dispatch_event("input")
    inp.dispatch_event("change")
    if next_btn.is_enabled():
        next_btn.click()
        page.wait_for_timeout(150)

    if page.locator('[data-testid="quiz-step-4"]').is_visible():
        assert not page.locator('[data-testid="quiz-step-5"]').is_visible()
    else:
        clamped = inp.input_value().strip()
        assert not clamped.startswith("-"), f"Expected non-negative clamped value, got {clamped!r}"
        assert float(clamped or "0") >= 0.0


# ---------------------------------------------------------------------------
# F8: Country, Language & Lifestyle Preferences Boundaries (5 tests)
# ---------------------------------------------------------------------------


def test_t2_f8_01_api_open_worldwide_empty_preferences(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            preferred_countries=[],
            preferred_languages=[],
            lifestyle_tags=[],
            strict_country_filter=False,
        ),
    )
    assert resp.status_code == 200
    insts = resp.json()["recommended_institutions"]
    countries = {extract_institution_country_code(x) for x in insts}
    assert len(countries) >= 2


def test_t2_f8_02_api_strict_unknown_country_empty_or_422(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            preferred_countries=["ZZ"], strict_country_filter=True
        ),
    )
    assert resp.status_code in {200, 422}
    if resp.status_code == 200:
        assert resp.json()["recommended_institutions"] == []


def test_t2_f8_03_api_strict_flag_with_empty_countries_safe(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            preferred_countries=[], strict_country_filter=True
        ),
    )
    assert resp.status_code == 200


def test_t2_f8_04_api_invalid_lifestyle_tag_422(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(lifestyle_tags=["moon-base"]),
    )
    assert resp.status_code == 422


def test_t2_f8_05_ui_strict_toggle_tracks_final_on_state(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="start-quiz-btn"]').click()
    select_grade_track(page, "post-9th")
    for _ in range(4):
        page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-5"]').wait_for(state="visible")

    select_country_toggle(page, "JP", True)
    strict = page.locator('[data-testid="strict-country-toggle"]').first
    set_toggle(strict, True)
    set_toggle(strict, False)
    set_toggle(strict, True)
    assert is_toggle_active(strict)

    page.locator('[data-testid="quiz-submit-btn"]').click()
    page.locator('[data-testid="results-view"]').wait_for(state="visible")
    card_ids = collect_card_ids(page, "institution-card-")
    assert len(card_ids) >= 1
    for cid in card_ids:
        txt = page.locator(f'[data-testid="institution-card-{cid}"]').inner_text().upper()
        assert re.search(r"\b(JP|JAPAN|TOKYO)\b", txt)


# ---------------------------------------------------------------------------
# F9: Recommendation & Match Explanation Engine Boundaries (6 tests)
# ---------------------------------------------------------------------------


def test_t2_f9_01_api_max_budget_filter_only_excludes_over_budget(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            budget_amount=15000, currency="USD", max_budget_filter_only=True
        ),
    )
    assert resp.status_code == 200
    for inst in resp.json()["recommended_institutions"]:
        assert inst["cost_summary"]["budget_fit"] != "over_budget"


def test_t2_f9_02_api_max_budget_filter_1_usd_keeps_majors(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            budget_amount=1, currency="USD", max_budget_filter_only=True
        ),
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["recommended_majors"]) >= 1
    for inst in data["recommended_institutions"]:
        assert inst["cost_summary"]["budget_fit"] != "over_budget"


def test_t2_f9_03_api_recommendations_deterministic(
    api_client: httpx.Client,
) -> None:
    payload = build_quiz_payload(
        grade_track="post-11th",
        subject_overrides={"mathematics": (4, 5), "physics": (4, 4)},
        preferred_activities=["robotics_coding"],
    )
    r1 = api_client.post("/api/recommendations", json=payload).json()
    r2 = api_client.post("/api/recommendations", json=payload).json()
    m1 = [(extract_major_id(m), m["score"]) for m in r1["recommended_majors"]]
    m2 = [(extract_major_id(m), m["score"]) for m in r2["recommended_majors"]]
    i1 = [
        (extract_institution_id(x["institution"]), x["score"])
        for x in r1["recommended_institutions"]
    ]
    i2 = [
        (extract_institution_id(x["institution"]), x["score"])
        for x in r2["recommended_institutions"]
    ]
    assert m1 == m2
    assert i1 == i2


def test_t2_f9_04_api_scores_bounded_0_to_100_across_extremes(
    api_client: httpx.Client,
) -> None:
    payloads = [
        build_quiz_payload(default_knowledge=1, default_enjoyment=1),
        build_quiz_payload(default_knowledge=5, default_enjoyment=5),
        build_quiz_payload(subject_overrides={"mathematics": (5, 1)}),
        build_quiz_payload(budget_amount=0),
        build_quiz_payload(preferred_countries=["CH"], strict_country_filter=True),
    ]
    for p in payloads:
        data = api_client.post("/api/recommendations", json=p).json()
        for m in data["recommended_majors"]:
            assert 0.0 <= float(m["score"]) <= 100.0
        for inst in data["recommended_institutions"]:
            assert 0.0 <= float(inst["score"]) <= 100.0


def test_t2_f9_05_api_four_contrasting_profiles_produce_distinct_majors(
    api_client: httpx.Client,
) -> None:
    profiles = [
        build_quiz_payload(
            grade_track="post-9th",
            subject_overrides={"computer_science": (5, 5), "mathematics": (5, 5)},
            preferred_activities=["robotics_coding"],
        ),
        build_quiz_payload(
            grade_track="post-9th",
            subject_overrides={"art_design": (5, 5), "literature_writing": (5, 5)},
            preferred_activities=["art_media"],
        ),
        build_quiz_payload(
            grade_track="post-11th",
            subject_overrides={"biology": (5, 5), "chemistry": (5, 5)},
            preferred_activities=["research_olympiads"],
        ),
        build_quiz_payload(
            grade_track="post-11th",
            subject_overrides={"economics_business": (5, 5), "history_social": (4, 4)},
            preferred_activities=["entrepreneurship", "debate_mun"],
        ),
    ]
    top_majors: list[str] = []
    for p in profiles:
        res = api_client.post("/api/recommendations", json=p).json()
        top_majors.append(extract_major_id(res["recommended_majors"][0]))
    assert len(set(top_majors)) >= 3


def test_t2_f9_06_ui_burnout_profile_renders_caution_and_art_pivot(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    complete_quiz_ui(
        page,
        grade_track="post-11th",
        subject_ratings={"mathematics": (5, 1), "art_design": (3, 5)},
        activities=["art_media"],
    )
    results_text = page.locator('[data-testid="results-view"]').inner_text().lower()
    assert any(
        kw in results_text
        for kw in ("enjoyment", "burnout", "caution", "interest", "low joy")
    )
    top_major_text = (
        page.locator('[data-testid^="major-card-"]').first.inner_text().lower()
    )
    assert any(kw in top_major_text for kw in ("art", "design", "media", "ux"))


# ---------------------------------------------------------------------------
# F10: 5-Category Cost Accounting & Budget Fit Boundaries (6 tests)
# ---------------------------------------------------------------------------


def test_t2_f10_01_api_all_institutions_5_category_invariant(
    api_client: httpx.Client,
) -> None:
    items = api_client.get("/api/institutions").json()["items"]
    assert len(items) >= 28
    for item in items:
        verify_cost_summary(item["cost_summary"], expected_currency="USD")


def test_t2_f10_02_api_all_11_currencies_5_category_invariant(
    api_client: httpx.Client,
) -> None:
    for cur in ("USD", "EUR", "GBP", "CAD", "AUD", "JPY", "SGD", "KRW", "CHF", "CZK", "PLN"):
        resp = api_client.get("/api/institutions", params={"currency": cur})
        assert resp.status_code == 200
        for item in resp.json()["items"][:5]:
            verify_cost_summary(
                item["cost_summary"], expected_currency=cur, tolerance=0.05
            )


def test_t2_f10_03_api_exact_budget_equals_cost_is_within_budget(
    api_client: httpx.Client,
) -> None:
    first = api_client.get("/api/institutions").json()["items"][0]
    iid = extract_institution_id(first["institution"])
    exact_total = float(first["cost_summary"]["annual_usd"]["annual_total"])
    resp = api_client.get(
        f"/api/institutions/{iid}",
        params={
            "currency": "USD",
            "budget_amount": exact_total,
            "budget_period": "annual",
        },
    )
    assert resp.status_code == 200
    cs = resp.json()["cost_summary"]
    assert cs["budget_fit"] == "within_budget"
    assert abs(float(cs["budget_delta_display"])) <= 0.02


def test_t2_f10_04_api_stretch_vs_over_budget_15pct_boundary(
    api_client: httpx.Client,
) -> None:
    items = api_client.get("/api/institutions").json()["items"]
    target = next(
        x for x in items if float(x["cost_summary"]["annual_usd"]["annual_total"]) > 1000.0
    )
    iid = extract_institution_id(target["institution"])
    annual = float(target["cost_summary"]["annual_usd"]["annual_total"])

    stretch_budget = round(annual / 1.14, 2)
    over_budget = round(annual / 1.16, 2)

    r_stretch = api_client.get(
        f"/api/institutions/{iid}",
        params={"currency": "USD", "budget_amount": stretch_budget, "budget_period": "annual"},
    ).json()
    r_over = api_client.get(
        f"/api/institutions/{iid}",
        params={"currency": "USD", "budget_amount": over_budget, "budget_period": "annual"},
    ).json()
    assert r_stretch["cost_summary"]["budget_fit"] == "stretch"
    assert r_over["cost_summary"]["budget_fit"] == "over_budget"


def test_t2_f10_05_api_detail_zero_budget_negative_delta(
    api_client: httpx.Client,
) -> None:
    first = api_client.get("/api/institutions").json()["items"][0]
    iid = extract_institution_id(first["institution"])
    annual = float(first["cost_summary"]["annual_usd"]["annual_total"])
    resp = api_client.get(
        f"/api/institutions/{iid}",
        params={"currency": "USD", "budget_amount": 0, "budget_period": "annual"},
    )
    assert resp.status_code == 200
    cs = resp.json()["cost_summary"]
    if annual > 0:
        assert cs["budget_fit"] == "over_budget"
    assert abs(float(cs["budget_delta_display"]) + annual) <= 0.05


def test_t2_f10_06_api_detail_negative_budget_422(
    api_client: httpx.Client,
) -> None:
    iid = extract_institution_id(
        api_client.get("/api/institutions").json()["items"][0]["institution"]
    )
    resp = api_client.get(
        f"/api/institutions/{iid}", params={"budget_amount": -10}
    )
    assert resp.status_code == 422


# ---------------------------------------------------------------------------
# F11: Timing, Requirements & Schedule Breakdown Boundaries (5 tests)
# ---------------------------------------------------------------------------


def test_t2_f11_01_api_all_post_9th_have_minor_guardian_rules(
    api_client: httpx.Client,
) -> None:
    items = api_client.get(
        "/api/institutions", params={"grade_track": "post-9th"}
    ).json()["items"]
    assert len(items) >= 12
    for item in items:
        iid = extract_institution_id(item["institution"])
        detail = api_client.get(f"/api/institutions/{iid}").json()
        sched = extract_schedule(detail["institution"])
        verify_schedule_details(sched)
        rule = sched["what_is_required"]["age_and_guardian_rule"].lower()
        assert any(
            kw in rule
            for kw in (
                "minor",
                "age",
                "guardian",
                "consent",
                "supervis",
                "parent",
                "14",
                "15",
                "16",
            )
        ), f"Post-9th {iid} guardian rule unclear: {rule}"


def test_t2_f11_02_api_all_post_11th_have_prerequisites_and_age_rules(
    api_client: httpx.Client,
) -> None:
    items = api_client.get(
        "/api/institutions", params={"grade_track": "post-11th"}
    ).json()["items"]
    assert len(items) >= 16
    for item in items:
        iid = extract_institution_id(item["institution"])
        detail = api_client.get(f"/api/institutions/{iid}").json()
        sched = extract_schedule(detail["institution"])
        verify_schedule_details(sched)
        assert len(sched["what_is_required"]["academic_prerequisites"].strip()) >= 10


def test_t2_f11_03_api_all_institutions_have_complete_3_part_schedules(
    api_client: httpx.Client,
) -> None:
    items = api_client.get("/api/institutions").json()["items"]
    assert len(items) >= 28
    for item in items:
        iid = extract_institution_id(item["institution"])
        detail = api_client.get(f"/api/institutions/{iid}").json()
        verify_schedule_details(extract_schedule(detail["institution"]))


def test_t2_f11_04_ui_modal_closes_via_escape_and_close_button(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="nav-explorer"]').click()
    first_card = page.locator('[data-testid^="explorer-card-"]').first
    modal = open_detail_modal_from_card(page, first_card)
    close_detail_modal(page)
    assert not modal.is_visible()

    modal = open_detail_modal_from_card(page, first_card)
    page.keyboard.press("Escape")
    page.wait_for_timeout(150)
    if modal.is_visible():
        close_detail_modal(page)
        assert not modal.is_visible()
    assert page.locator('[data-testid="explorer-view"]').is_visible()


def test_t2_f11_05_ui_modal_reflects_updated_currency_jpy(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="nav-explorer"]').click()
    set_select_or_control(
        page.locator('[data-testid="explorer-currency-select"]').first, "JPY"
    )
    page.wait_for_timeout(150)
    modal = open_detail_modal_from_card(
        page, page.locator('[data-testid^="explorer-card-"]').first
    )
    cost_sec = modal.locator('[data-testid="detail-cost-section"]').first
    if not cost_sec.is_visible():
        modal.get_by_role("button", name="Cost", exact=False).first.click()
    txt = cost_sec.inner_text()
    assert "JPY" in txt or "¥" in txt
    close_detail_modal(page)


# ---------------------------------------------------------------------------
# F12: Interactive Explorer & Live Filtering Boundaries (6 tests)
# ---------------------------------------------------------------------------


def test_t2_f12_01_ui_explorer_zero_match_empty_state_and_reset(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="nav-explorer"]').click()
    page.locator('[data-testid="explorer-search-input"]').fill(
        "zzzz_nonexistent_institution_999"
    )
    page.wait_for_timeout(150)
    assert page.locator('[data-testid^="explorer-card-"]').count() == 0
    view_txt = page.locator('[data-testid="explorer-view"]').inner_text().lower()
    assert any(kw in view_txt for kw in ("no ", "empty", "match", "found", "reset"))
    page.locator('[data-testid="explorer-reset-btn"]').click()
    page.wait_for_timeout(150)
    assert page.locator('[data-testid^="explorer-card-"]').count() >= 28


def test_t2_f12_02_api_explorer_zero_max_budget_safe(
    api_client: httpx.Client,
) -> None:
    resp = api_client.get(
        "/api/institutions", params={"max_budget": 0, "currency": "USD"}
    )
    assert resp.status_code == 200
    data = resp.json()
    for item in data["items"]:
        assert float(item["cost_summary"]["display"]["annual_total"]) == 0.0


def test_t2_f12_03_ui_explorer_xss_and_sqli_strings_safe(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="nav-explorer"]').click()
    search = page.locator('[data-testid="explorer-search-input"]').first
    for payload in ("<script>window.__xss=1</script>", "' OR 1=1--"):
        search.fill(payload)
        page.wait_for_timeout(150)
        assert page.locator('[data-testid^="explorer-card-"]').count() == 0
        assert page.evaluate("() => window.__xss") is None


def test_t2_f12_04_api_explorer_500_char_query_safe(
    api_client: httpx.Client,
) -> None:
    resp = api_client.get("/api/institutions", params={"q": "x" * 500})
    assert resp.status_code in {200, 422}
    if resp.status_code == 200:
        assert resp.json()["total"] == 0


def test_t2_f12_05_api_explorer_negative_max_budget_422(
    api_client: httpx.Client,
) -> None:
    resp = api_client.get("/api/institutions", params={"max_budget": -100})
    assert resp.status_code == 422


def test_t2_f12_06_ui_explorer_rapid_filter_changes_settle_cleanly(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="nav-explorer"]').click()
    track_sel = page.locator('[data-testid="explorer-track-select"]').first
    cur_sel = page.locator('[data-testid="explorer-currency-select"]').first

    set_select_or_control(track_sel, "post-9th")
    set_select_or_control(cur_sel, "KRW")
    set_select_or_control(track_sel, "post-11th")
    set_select_or_control(cur_sel, "EUR")
    set_select_or_control(track_sel, "")
    page.wait_for_timeout(200)

    cards = page.locator('[data-testid^="explorer-card-"]')
    assert cards.count() >= 28
    assert "EUR" in cards.first.inner_text() or "€" in cards.first.inner_text()


# ---------------------------------------------------------------------------
# F13: Live External Enrichment & Fallback Boundaries (5 tests)
# ---------------------------------------------------------------------------


def test_t2_f13_01_api_offline_mode_all_endpoints_builtin_fallback(
    isolated_server: Callable[
        [dict[str, str] | None], contextlib.AbstractContextManager[str]
    ],
) -> None:
    with (
        isolated_server({"UF_OFFLINE_MODE": "1"}) as url,
        httpx.Client(base_url=url, timeout=10.0, trust_env=False) as client,
    ):
        health = client.get("/api/health").json()
        assert health["offline_mode"] is True
        assert health["data_freshness"] == "builtin_fallback"

        opts = client.get("/api/quiz/options").json()
        assert opts["data_freshness"] == "builtin_fallback"

        insts = client.get("/api/institutions").json()
        assert insts["data_freshness"] == "builtin_fallback"
        iid = extract_institution_id(insts["items"][0]["institution"])

        countries = client.get("/api/countries").json()
        assert countries["data_freshness"] == "builtin_fallback"

        detail = client.get(f"/api/institutions/{iid}").json()
        assert detail["enrichment"]["data_freshness"] == "builtin_fallback"


def test_t2_f13_02_api_upstream_http_500_degrades_cleanly(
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
            health = client.get("/api/health")
            assert health.status_code == 200
            assert health.json()["data_freshness"] in VALID_FRESHNESS
            rec = client.post("/api/recommendations", json=build_quiz_payload())
            assert rec.status_code == 200
            assert len(rec.json()["recommended_institutions"]) >= 1


def test_t2_f13_03_api_upstream_timeout_circuit_breaker_fast_fallback(
    isolated_server: Callable[
        [dict[str, str] | None], contextlib.AbstractContextManager[str]
    ],
    fault_upstream_factory: Callable[
        [Any, float], contextlib.AbstractContextManager[Any]
    ],
) -> None:
    with fault_upstream_factory("timeout", 4.5) as fault:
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
            httpx.Client(base_url=url, timeout=15.0, trust_env=False) as client,
        ):
            t0 = time.monotonic()
            r1 = client.get("/api/countries")
            assert r1.status_code == 200
            assert r1.json()["total"] >= 14

            t1 = time.monotonic()
            r2 = client.get("/api/institutions")
            elapsed2 = time.monotonic() - t1
            assert r2.status_code == 200
            assert elapsed2 < 6.0
            assert time.monotonic() - t0 < 14.0


def test_t2_f13_04_api_upstream_http_200_error_payload_rejected(
    isolated_server: Callable[
        [dict[str, str] | None], contextlib.AbstractContextManager[str]
    ],
    fault_upstream_factory: Callable[
        [Any, float], contextlib.AbstractContextManager[Any]
    ],
) -> None:
    with fault_upstream_factory("http_200_error", 4.5) as fault:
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
            insts_resp = client.get("/api/institutions")
            assert insts_resp.status_code == 200
            inst_id = extract_institution_id(insts_resp.json()["items"][0]["institution"])

            detail_resp = client.get(f"/api/institutions/{inst_id}")
            assert detail_resp.status_code == 200
            detail_data = detail_resp.json()
            assert detail_data["enrichment"]["data_freshness"] in VALID_FRESHNESS
            assert isinstance(detail_data["enrichment"]["official_domains"], list)
            assert isinstance(detail_data["enrichment"]["official_web_pages"], list)

            opts = client.get("/api/quiz/options")
            assert opts.status_code == 200
            data = opts.json()
            assert data["data_freshness"] in VALID_FRESHNESS
            assert float(data["fx_rates"]["USD"]) == 1.0
            assert len(data["countries"]) >= 14

            assert fault.request_count >= 1
            assert fault.http_200_error_count >= 1


def test_t2_f13_05_ui_external_network_blocked_zero_console_errors(
    page: Page, server_url: str
) -> None:
    blocked_urls = install_external_block_guard(page)
    open_app(page, server_url)
    assert page.locator('[data-testid="data-freshness-badge"]').is_visible()
    complete_quiz_ui(page, grade_track="post-9th")
    modal = open_detail_modal_from_card(
        page, page.locator('[data-testid^="institution-card-"]').first
    )
    close_detail_modal(page)
    assert modal.is_hidden()
    page.locator('[data-testid="nav-explorer"]').click()
    assert page.locator('[data-testid^="explorer-card-"]').count() >= 28
    assert blocked_urls == []


# ---------------------------------------------------------------------------
# F14: Shortlist / Side-by-Side Comparison Boundaries (5 tests)
# ---------------------------------------------------------------------------


def test_t2_f14_01_ui_corrupt_localstorage_recovers_cleanly(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.evaluate(
        """() => {
            for (const key of Object.keys(localStorage)) {
                localStorage.setItem(key, "{corrupt");
            }
            const keys = [
                "shortlist",
                "uf_shortlist",
                "university_finder_shortlist",
                "compare_ids",
            ];
            for (const k of keys) {
                localStorage.setItem(k, "{corrupt");
            }
        }"""
    )
    page.reload(wait_until="domcontentloaded")
    page.locator('[data-testid="nav-compare"]').wait_for(state="visible")
    page.locator('[data-testid="nav-compare"]').click()
    compare_view = page.locator('[data-testid="compare-view"]')
    compare_view.wait_for(state="visible")
    assert compare_view.is_visible()


def test_t2_f14_02_ui_empty_shortlist_compare_view(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="nav-compare"]').click()
    compare_view = page.locator('[data-testid="compare-view"]')
    compare_view.wait_for(state="visible")
    assert len(compare_view.inner_text().strip()) > 10


def test_t2_f14_03_ui_bookmark_four_institutions_safe(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="nav-explorer"]').click()
    ids = collect_card_ids(page, "explorer-card-")[:4]
    assert len(ids) == 4
    names: dict[str, str | None] = {}
    for iid in ids:
        names[iid] = extract_card_heading(
            page.locator(f'[data-testid="explorer-card-{iid}"]').first
        )
        page.locator(f'[data-testid="shortlist-toggle-{iid}"]').first.click()
    page.locator('[data-testid="nav-compare"]').click()
    compare_view = page.locator('[data-testid="compare-view"]')
    compare_view.wait_for(state="visible")
    # Either capped at 3 or renders all 4 cleanly
    rendered = sum(
        1 for iid in ids if is_institution_in_compare_view(page, iid, names[iid])
    )
    assert rendered >= 3


def test_t2_f14_04_ui_stale_shortlist_id_ignored_safely(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="nav-explorer"]').click()
    first_id = collect_card_ids(page, "explorer-card-")[0]
    page.locator(f'[data-testid="shortlist-toggle-{first_id}"]').first.click()
    page.evaluate(
        """() => {
            for (const key of Object.keys(localStorage)) {
                const raw = localStorage.getItem(key) || "";
                if (raw.includes("[")) {
                    localStorage.setItem(key, JSON.stringify(["fake_inst_999"]));
                }
            }
        }"""
    )
    page.reload(wait_until="domcontentloaded")
    page.locator('[data-testid="nav-compare"]').click()
    compare_view = page.locator('[data-testid="compare-view"]')
    compare_view.wait_for(state="visible")
    assert compare_view.is_visible()


def test_t2_f14_05_ui_rapid_bookmark_toggle_on_off_on(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="nav-explorer"]').click()
    target_id = collect_card_ids(page, "explorer-card-")[0]
    target_name = extract_card_heading(
        page.locator(f'[data-testid="explorer-card-{target_id}"]').first
    )
    btn = page.locator(f'[data-testid="shortlist-toggle-{target_id}"]').first
    btn.click()
    btn.click()
    btn.click()
    page.locator('[data-testid="nav-compare"]').click()
    page.locator('[data-testid="compare-view"]').wait_for(state="visible")
    assert_institution_in_compare_view(page, target_id, target_name)


# ---------------------------------------------------------------------------
# F15: Quick Profile Presets Boundaries (5 tests)
# ---------------------------------------------------------------------------


def test_t2_f15_01_ui_preset_9th_overridden_to_11th_and_40000(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="preset-9th"]').first.click()
    wait_for_preset_transition(page)
    if not page.locator('[data-testid="quiz-step-1"]').is_visible():
        page.locator('[data-testid="nav-quiz"]').click()
        page.locator('[data-testid="quiz-step-1"]').wait_for(state="visible")
    select_grade_track(page, "post-11th")
    for _ in range(3):
        page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-4"]').wait_for(state="visible")
    fill_budget_step(page, 40000, "annual", "USD")
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-5"]').wait_for(state="visible")
    page.locator('[data-testid="quiz-submit-btn"]').click()
    page.locator('[data-testid="results-view"]').wait_for(state="visible")
    assert page.locator('[data-testid^="institution-card-"]').count() >= 1


def test_t2_f15_02_ui_preset_9th_then_preset_11th_replaces_cleanly(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="preset-9th"]').first.click()
    wait_for_preset_transition(page)
    if not page.locator('[data-testid="preset-11th"]').first.is_visible():
        page.locator('[data-testid="nav-quiz"]').click()
    page.locator('[data-testid="preset-11th"]').first.click()
    wait_for_preset_transition(page)
    if page.locator('[data-testid="quiz-step-1"]').is_visible():
        assert is_toggle_active(page.locator('[data-testid="track-post-11th"]').first)
    else:
        assert page.locator('[data-testid="results-view"]').is_visible()


def test_t2_f15_03_api_all_presets_submit_cleanly(
    api_client: httpx.Client,
) -> None:
    presets = api_client.get("/api/quiz/options").json()["presets"]
    assert len(presets) >= 2
    submitted_count = 0
    for preset in presets:
        payload = preset.get("payload", preset.get("submission", preset))
        if not isinstance(payload, dict) or "grade_track" not in payload:
            continue
        resp = api_client.post("/api/recommendations", json=payload)
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["recommended_majors"]) >= 1
        assert len(data["recommended_institutions"]) >= 1
        submitted_count += 1
    assert submitted_count >= 2, f"Expected >=2 submittable presets, got {submitted_count}"


def test_t2_f15_04_ui_preset_9th_zero_budget_renders_cleanly(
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
    fill_budget_step(page, 0, "annual", "USD")
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-5"]').wait_for(state="visible")
    page.locator('[data-testid="quiz-submit-btn"]').click()
    page.locator('[data-testid="results-view"]').wait_for(state="visible")
    assert page.locator('[data-testid^="institution-card-"]').count() >= 1


def test_t2_f15_05_ui_preset_11th_detail_and_shortlist_chain(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="preset-11th"]').first.click()
    wait_for_preset_transition(page)
    if not page.locator('[data-testid="results-view"]').is_visible():
        for _ in range(4):
            if page.locator('[data-testid="quiz-next-btn"]').is_visible():
                page.locator('[data-testid="quiz-next-btn"]').click()
        page.locator('[data-testid="quiz-submit-btn"]').click()
        page.locator('[data-testid="results-view"]').wait_for(state="visible")

    card_ids = collect_card_ids(page, "institution-card-")
    assert len(card_ids) >= 1
    first_id = card_ids[0]
    first_card = page.locator(f'[data-testid="institution-card-{first_id}"]').first
    first_name = extract_card_heading(first_card)
    open_detail_modal_from_card(page, first_card)
    close_detail_modal(page)
    page.locator(f'[data-testid="shortlist-toggle-{first_id}"]').first.click()
    page.locator('[data-testid="nav-compare"]').click()
    page.locator('[data-testid="compare-view"]').wait_for(state="visible")
    assert_institution_in_compare_view(page, first_id, first_name)
