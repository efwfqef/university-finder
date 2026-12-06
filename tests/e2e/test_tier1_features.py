from __future__ import annotations

import contextlib
import re
from collections.abc import Callable
from typing import Any

import httpx
from playwright.sync_api import Page
from tests.e2e._helpers import (
    ACTIVITY_IDS,
    CURRENCIES,
    EXPECTED_COUNTRIES,
    LIFESTYLE_TAGS,
    SUBJECT_IDS,
    VALID_FRESHNESS,
    assert_institution_in_compare_view,
    assert_institution_not_in_compare_view,
    build_quiz_payload,
    close_detail_modal,
    collect_card_ids,
    complete_quiz_ui,
    ensure_modal_section_visible,
    extract_card_heading,
    extract_country_code,
    extract_institution_country_code,
    extract_institution_id,
    extract_institution_name,
    extract_institution_track,
    extract_languages_from_options,
    extract_major_id,
    extract_major_name,
    extract_option_id,
    extract_schedule,
    fill_budget_step,
    flatten_strings,
    get_rating_value,
    is_toggle_active,
    open_app,
    open_detail_modal_from_card,
    select_grade_track,
    set_select_or_control,
    set_subject_rating,
    set_toggle,
    verify_cost_summary,
    verify_schedule_details,
    wait_for_preset_transition,
)

# ---------------------------------------------------------------------------
# F1: Dual Grade-Track Institution Catalog (6 tests)
# ---------------------------------------------------------------------------


def test_t1_f1_01_health_catalog_counts(api_client: httpx.Client) -> None:
    resp = api_client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    counts = data["catalog_counts"]
    assert counts["institutions"] >= 28
    assert counts["post_9th_institutions"] >= 12
    assert counts["post_11th_institutions"] >= 16
    assert counts["countries"] >= 14
    assert counts["majors"] >= 18


def test_t1_f1_02_post_9th_institution_catalog(api_client: httpx.Client) -> None:
    resp = api_client.get("/api/institutions", params={"grade_track": "post-9th"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 12
    assert len(data["items"]) == data["total"]
    for item in data["items"]:
        inst = item["institution"]
        assert extract_institution_track(inst) == "post-9th"


def test_t1_f1_03_post_11th_institution_catalog_disjoint(
    api_client: httpx.Client,
) -> None:
    all_resp = api_client.get("/api/institutions")
    r9 = api_client.get("/api/institutions", params={"grade_track": "post-9th"})
    r11 = api_client.get("/api/institutions", params={"grade_track": "post-11th"})
    assert all_resp.status_code == 200
    assert r9.status_code == 200
    assert r11.status_code == 200

    d9 = r9.json()
    d11 = r11.json()
    d_all = all_resp.json()
    assert d11["total"] >= 16
    assert len(d11["items"]) == d11["total"]

    ids_9 = {extract_institution_id(x["institution"]) for x in d9["items"]}
    ids_11 = {extract_institution_id(x["institution"]) for x in d11["items"]}
    assert ids_9.isdisjoint(ids_11)
    assert d9["total"] + d11["total"] == d_all["total"]


def test_t1_f1_04_institution_detail_both_tracks(api_client: httpx.Client) -> None:
    r9 = api_client.get("/api/institutions", params={"grade_track": "post-9th"})
    r11 = api_client.get("/api/institutions", params={"grade_track": "post-11th"})
    id9 = extract_institution_id(r9.json()["items"][0]["institution"])
    id11 = extract_institution_id(r11.json()["items"][0]["institution"])

    for target_id, expected_track in ((id9, "post-9th"), (id11, "post-11th")):
        detail_resp = api_client.get(f"/api/institutions/{target_id}")
        assert detail_resp.status_code == 200
        detail = detail_resp.json()
        assert extract_institution_track(detail["institution"]) == expected_track
        assert detail["country"]
        assert len(detail["majors"]) >= 1
        verify_cost_summary(detail["cost_summary"], expected_currency="USD")
        assert "enrichment" in detail
        text = flatten_strings(detail["institution"]).lower()
        assert len(text) > 20


def test_t1_f1_05_unfiltered_institutions_structure(api_client: httpx.Client) -> None:
    resp = api_client.get("/api/institutions")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 28
    assert data["currency"] == "USD"
    assert len(data["items"]) == data["total"]
    for item in data["items"]:
        assert item["institution"]
        assert item["country"]
        assert item["cost_summary"]
        assert len(item["matching_majors"]) >= 1


def test_t1_f1_06_ui_explorer_track_switching(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="nav-explorer"]').click()
    page.locator('[data-testid="explorer-view"]').wait_for(state="visible")

    track_sel = page.locator('[data-testid="explorer-track-select"]').first
    set_select_or_control(track_sel, "post-9th")
    page.wait_for_timeout(150)
    cards_9 = page.locator('[data-testid^="explorer-card-"]').count()
    assert cards_9 >= 12

    set_select_or_control(track_sel, "post-11th")
    page.wait_for_timeout(150)
    cards_11 = page.locator('[data-testid^="explorer-card-"]').count()
    assert cards_11 >= 16


# ---------------------------------------------------------------------------
# F2: Global Country Profiles (5 tests)
# ---------------------------------------------------------------------------


def test_t1_f2_01_countries_catalog_coverage(api_client: httpx.Client) -> None:
    resp = api_client.get("/api/countries")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 14
    assert data["data_freshness"] in VALID_FRESHNESS
    codes = {extract_country_code(c) for c in data["items"]}
    assert EXPECTED_COUNTRIES.issubset(codes)


def test_t1_f2_02_country_profile_practical_fields(
    api_client: httpx.Client,
) -> None:
    resp = api_client.get("/api/countries")
    assert resp.status_code == 200
    items = resp.json()["items"]
    assert len(items) >= 14
    for country in items:
        joined = flatten_strings(country).lower()
        assert any(kw in joined for kw in ("visa", "permit", "residence"))
        assert any(kw in joined for kw in ("minor", "guardian", "age", "parent", "18"))
        assert any(kw in joined for kw in ("work", "hours", "employment", "part-time"))
        assert any(kw in joined for kw in ("health", "insurance", "medical"))
        assert any(kw in joined for kw in ("housing", "dorm", "rent", "accommodation"))


def test_t1_f2_03_institutions_span_all_14_countries(
    api_client: httpx.Client,
) -> None:
    resp = api_client.get("/api/institutions")
    assert resp.status_code == 200
    codes = {
        extract_institution_country_code(item) for item in resp.json()["items"]
    }
    assert EXPECTED_COUNTRIES.issubset(codes)


def test_t1_f2_04_filter_institutions_by_de_and_jp(
    api_client: httpx.Client,
) -> None:
    for code in ("DE", "JP"):
        resp = api_client.get("/api/institutions", params={"country": code})
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] >= 1
        for item in data["items"]:
            assert extract_institution_country_code(item) == code


def test_t1_f2_05_ui_detail_modal_country_section(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="nav-explorer"]').click()
    page.locator('[data-testid="explorer-view"]').wait_for(state="visible")
    first_card = page.locator('[data-testid^="explorer-card-"]').first
    modal = open_detail_modal_from_card(page, first_card)
    country_sec = ensure_modal_section_visible(
        modal, "detail-country-section", ("country", "visa", "living")
    )
    text = country_sec.inner_text().lower()
    assert len(text.strip()) > 30
    assert any(kw in text for kw in ("visa", "work", "housing", "health", "guardian"))
    close_detail_modal(page)


# ---------------------------------------------------------------------------
# F3: Major & Profession Catalog (5 tests)
# ---------------------------------------------------------------------------


def test_t1_f3_01_quiz_options_canonical_lists(api_client: httpx.Client) -> None:
    resp = api_client.get("/api/quiz/options")
    assert resp.status_code == 200
    data = resp.json()
    subjects = {extract_option_id(s) for s in data["subjects"]}
    activities = {extract_option_id(a) for a in data["activities"]}
    currencies = {extract_option_id(c) for c in data["currencies"]}
    lifestyle = {extract_option_id(t) for t in data["lifestyle_tags"]}
    countries = {extract_option_id(c).upper() for c in data["countries"]}

    assert subjects == set(SUBJECT_IDS)
    assert activities == set(ACTIVITY_IDS)
    assert currencies == set(CURRENCIES)
    assert lifestyle == set(LIFESTYLE_TAGS)
    assert EXPECTED_COUNTRIES.issubset(countries)


def test_t1_f3_02_stem_profile_recommends_stem_majors(
    api_client: httpx.Client,
) -> None:
    payload = build_quiz_payload(
        grade_track="post-11th",
        subject_overrides={
            "mathematics": (5, 5),
            "computer_science": (5, 5),
            "physics": (4, 4),
        },
        preferred_activities=["robotics_coding"],
    )
    resp = api_client.post("/api/recommendations", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    majors = data["recommended_majors"]
    assert len(majors) >= 3
    top_text = flatten_strings(majors[:3]).lower()
    assert any(
        kw in top_text
        for kw in ("computer", "software", "data", "robot", "engineer", "math", "ai")
    )


def test_t1_f3_03_arts_profile_recommends_distinct_creative_majors(
    api_client: httpx.Client,
) -> None:
    stem_payload = build_quiz_payload(
        grade_track="post-11th",
        subject_overrides={"mathematics": (5, 5), "computer_science": (5, 5)},
        preferred_activities=["robotics_coding"],
    )
    arts_payload = build_quiz_payload(
        grade_track="post-11th",
        subject_overrides={"art_design": (5, 5), "literature_writing": (5, 5)},
        preferred_activities=["art_media"],
    )
    stem_top = extract_major_id(
        api_client.post("/api/recommendations", json=stem_payload).json()[
            "recommended_majors"
        ][0]
    )
    arts_resp = api_client.post("/api/recommendations", json=arts_payload)
    assert arts_resp.status_code == 200
    arts_majors = arts_resp.json()["recommended_majors"]
    assert len(arts_majors) >= 3
    arts_top = extract_major_id(arts_majors[0])
    assert arts_top != stem_top
    top_text = flatten_strings(arts_majors[:3]).lower()
    assert any(
        kw in top_text
        for kw in ("art", "design", "media", "creative", "film", "ux", "arch", "writ")
    )


def test_t1_f3_04_filter_institutions_by_discovered_major_id(
    api_client: httpx.Client,
) -> None:
    payload = build_quiz_payload(
        grade_track="post-11th",
        subject_overrides={"mathematics": (5, 5), "computer_science": (5, 5)},
        preferred_activities=["robotics_coding"],
    )
    rec = api_client.post("/api/recommendations", json=payload).json()
    target_major_id = extract_major_id(rec["recommended_majors"][0])

    resp = api_client.get("/api/institutions", params={"major_id": target_major_id})
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 1
    for item in data["items"]:
        offered_ids = {extract_major_id(m) for m in item["matching_majors"]}
        assert target_major_id in offered_ids


def test_t1_f3_05_ui_results_render_recommended_majors(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    complete_quiz_ui(
        page,
        grade_track="post-11th",
        subject_ratings={"computer_science": (5, 5), "mathematics": (5, 4)},
        activities=["robotics_coding"],
    )
    majors_list = page.locator('[data-testid="recommended-majors-list"]')
    majors_list.wait_for(state="visible")
    major_cards = page.locator('[data-testid^="major-card-"]')
    assert major_cards.count() >= 1
    assert len(major_cards.first.inner_text().strip()) > 10


# ---------------------------------------------------------------------------
# F4: Quiz Step 1: Grade Track Selection (5 tests)
# ---------------------------------------------------------------------------


def test_t1_f4_01_ui_quiz_step1_track_options_visible(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="start-quiz-btn"]').click()
    page.locator('[data-testid="quiz-step-1"]').wait_for(state="visible")
    assert page.locator('[data-testid="track-post-9th"]').is_visible()
    assert page.locator('[data-testid="track-post-11th"]').is_visible()


def test_t1_f4_02_ui_select_post_9th_advances_to_step2(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="start-quiz-btn"]').click()
    page.locator('[data-testid="quiz-step-1"]').wait_for(state="visible")
    select_grade_track(page, "post-9th")
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-2"]').wait_for(state="visible")
    assert not page.locator('[data-testid="quiz-step-1"]').is_visible()


def test_t1_f4_03_ui_prev_btn_preserves_post_11th_selection(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="start-quiz-btn"]').click()
    page.locator('[data-testid="quiz-step-1"]').wait_for(state="visible")
    select_grade_track(page, "post-11th")
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-2"]').wait_for(state="visible")
    page.locator('[data-testid="quiz-prev-btn"]').click()
    page.locator('[data-testid="quiz-step-1"]').wait_for(state="visible")
    assert is_toggle_active(page.locator('[data-testid="track-post-11th"]').first)


def test_t1_f4_04_api_track_purity_identical_payloads(
    api_client: httpx.Client,
) -> None:
    r9 = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(grade_track="post-9th"),
    )
    r11 = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(grade_track="post-11th"),
    )
    assert r9.status_code == 200
    assert r11.status_code == 200
    insts_9 = r9.json()["recommended_institutions"]
    insts_11 = r11.json()["recommended_institutions"]
    assert len(insts_9) >= 1 and len(insts_11) >= 1
    assert all(
        extract_institution_track(m["institution"]) == "post-9th" for m in insts_9
    )
    assert all(
        extract_institution_track(m["institution"]) == "post-11th" for m in insts_11
    )
    ids_9 = {extract_institution_id(m["institution"]) for m in insts_9}
    ids_11 = {extract_institution_id(m["institution"]) for m in insts_11}
    assert ids_9.isdisjoint(ids_11)


def test_t1_f4_05_quiz_options_exposes_both_grade_tracks(
    api_client: httpx.Client,
) -> None:
    resp = api_client.get("/api/quiz/options")
    assert resp.status_code == 200
    tracks = {extract_option_id(t) for t in resp.json()["grade_tracks"]}
    assert tracks == {"post-9th", "post-11th"}


# ---------------------------------------------------------------------------
# F5: Quiz Step 2: Subject Knowledge & Enjoyment Matrix (5 tests)
# ---------------------------------------------------------------------------


def test_t1_f5_01_ui_step2_renders_all_12_subject_pairs(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="start-quiz-btn"]').click()
    select_grade_track(page, "post-9th")
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-2"]').wait_for(state="visible")
    for sid in SUBJECT_IDS:
        assert page.locator(f'[data-testid="subject-{sid}-knowledge"]').count() == 1
        assert page.locator(f'[data-testid="subject-{sid}-enjoyment"]').count() == 1


def test_t1_f5_02_ui_independent_knowledge_and_enjoyment_scales(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="start-quiz-btn"]').click()
    select_grade_track(page, "post-9th")
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-2"]').wait_for(state="visible")

    set_subject_rating(page, "mathematics", 5, 4)
    set_subject_rating(page, "physics", 2, 5)

    math_k = page.locator('[data-testid="subject-mathematics-knowledge"]').first
    math_e = page.locator('[data-testid="subject-mathematics-enjoyment"]').first
    phys_k = page.locator('[data-testid="subject-physics-knowledge"]').first
    phys_e = page.locator('[data-testid="subject-physics-enjoyment"]').first

    assert get_rating_value(math_k) == "5"
    assert get_rating_value(math_e) == "4"
    assert get_rating_value(phys_k) == "2"
    assert get_rating_value(phys_e) == "5"


def test_t1_f5_03_api_dominant_quadrant_subjects_populated(
    api_client: httpx.Client,
) -> None:
    payload = build_quiz_payload(
        grade_track="post-11th",
        subject_overrides={"mathematics": (5, 5)},
    )
    resp = api_client.post("/api/recommendations", json=payload)
    assert resp.status_code == 200
    summary = resp.json()["profile_summary"]
    assert summary["dominant_quadrant_subjects"]
    joined = flatten_strings(summary).lower()
    assert "math" in joined or "stem" in joined


def test_t1_f5_04_api_growth_passion_vs_low_enjoyment_caution(
    api_client: httpx.Client,
) -> None:
    passion_resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-11th",
            subject_overrides={"biology": (2, 5)},
        ),
    )
    low_joy_same_k_resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-11th",
            subject_overrides={"biology": (2, 1)},
        ),
    )
    burnout_resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-11th",
            subject_overrides={"biology": (5, 1)},
        ),
    )
    assert passion_resp.status_code == 200
    assert low_joy_same_k_resp.status_code == 200
    assert burnout_resp.status_code == 200

    def _best_bio_score(data: dict[str, Any]) -> float:
        for m in data["recommended_majors"]:
            if "bio" in extract_major_name(m).lower() or "bio" in extract_major_id(m).lower():
                return float(m["score"])
        return float(data["recommended_majors"][0]["score"])

    assert _best_bio_score(passion_resp.json()) > _best_bio_score(low_joy_same_k_resp.json())
    burnout_notes = flatten_strings(burnout_resp.json()).lower()
    assert any(
        kw in burnout_notes
        for kw in ("enjoyment", "burnout", "passion", "interest", "low joy")
    )


def test_t1_f5_05_ui_step2_persists_across_navigation(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="start-quiz-btn"]').click()
    select_grade_track(page, "post-9th")
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-2"]').wait_for(state="visible")
    set_subject_rating(page, "chemistry", 4, 2)
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-3"]').wait_for(state="visible")
    page.locator('[data-testid="quiz-prev-btn"]').click()
    page.locator('[data-testid="quiz-step-2"]').wait_for(state="visible")
    assert (
        get_rating_value(
            page.locator('[data-testid="subject-chemistry-knowledge"]').first
        )
        == "4"
    )
    assert (
        get_rating_value(
            page.locator('[data-testid="subject-chemistry-enjoyment"]').first
        )
        == "2"
    )


# ---------------------------------------------------------------------------
# F6: Quiz Step 3: Extracurricular Activities Picker (5 tests)
# ---------------------------------------------------------------------------


def test_t1_f6_01_ui_step3_renders_all_12_activities(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="start-quiz-btn"]').click()
    select_grade_track(page, "post-9th")
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-2"]').wait_for(state="visible")
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-3"]').wait_for(state="visible")
    for aid in ACTIVITY_IDS:
        assert page.locator(f'[data-testid="activity-{aid}"]').count() == 1


def test_t1_f6_02_ui_activity_selection_persists(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="start-quiz-btn"]').click()
    select_grade_track(page, "post-9th")
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-3"]').wait_for(state="visible")

    rob = page.locator('[data-testid="activity-robotics_coding"]').first
    res = page.locator('[data-testid="activity-research_olympiads"]').first
    set_toggle(rob, True)
    set_toggle(res, True)
    assert is_toggle_active(rob)
    assert is_toggle_active(res)

    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-4"]').wait_for(state="visible")
    page.locator('[data-testid="quiz-prev-btn"]').click()
    page.locator('[data-testid="quiz-step-3"]').wait_for(state="visible")
    assert is_toggle_active(page.locator('[data-testid="activity-robotics_coding"]').first)
    assert is_toggle_active(page.locator('[data-testid="activity-research_olympiads"]').first)


def test_t1_f6_03_api_activities_shift_recommended_majors(
    api_client: httpx.Client,
) -> None:
    stem_act = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-11th",
            preferred_activities=["robotics_coding", "research_olympiads"],
        ),
    ).json()
    arts_act = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-11th",
            preferred_activities=["art_media", "music_theater"],
        ),
    ).json()
    stem_top = {extract_major_id(m) for m in stem_act["recommended_majors"][:3]}
    arts_top = {extract_major_id(m) for m in arts_act["recommended_majors"][:3]}
    assert stem_top != arts_top


def test_t1_f6_04_api_culinary_activity_boosts_culinary_hospitality(
    api_client: httpx.Client,
) -> None:
    empty_resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(grade_track="post-11th", preferred_activities=[]),
    ).json()
    culinary_resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-11th", preferred_activities=["maker_culinary"]
        ),
    ).json()

    def _culinary_score(data: dict[str, Any]) -> float:
        for m in data["recommended_majors"]:
            txt = flatten_strings(m).lower()
            if "culinar" in txt or "hospital" in txt or "gastron" in txt:
                return float(m["score"])
        return 0.0

    assert _culinary_score(culinary_resp) > _culinary_score(empty_resp)


def test_t1_f6_05_api_explorer_filter_by_activity(api_client: httpx.Client) -> None:
    resp = api_client.get(
        "/api/institutions", params={"activity": "robotics_coding"}
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 1
    for item in data["items"]:
        inst_text = flatten_strings(item["institution"]).lower()
        assert "robotics_coding" in inst_text or "robot" in inst_text or "coding" in inst_text


# ---------------------------------------------------------------------------
# F7: Quiz Step 4: Budget & Currency Input (5 tests)
# ---------------------------------------------------------------------------


def test_t1_f7_01_ui_step4_budget_controls_visible(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="start-quiz-btn"]').click()
    select_grade_track(page, "post-9th")
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-4"]').wait_for(state="visible")
    assert page.locator('[data-testid="budget-amount-input"]').is_visible()
    assert page.locator('[data-testid="budget-period-select"]').is_visible()
    assert page.locator('[data-testid="budget-currency-select"]').is_visible()


def test_t1_f7_02_ui_step4_budget_entry_and_advance(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="start-quiz-btn"]').click()
    select_grade_track(page, "post-9th")
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-4"]').wait_for(state="visible")
    fill_budget_step(page, 25000, "annual", "USD")
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-5"]').wait_for(state="visible")
    assert page.locator('[data-testid="quiz-step-5"]').is_visible()


def test_t1_f7_03_api_monthly_usd_normalizes_to_12x_annual(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            budget_amount=2000, budget_period="monthly", currency="USD"
        ),
    )
    assert resp.status_code == 200
    data = resp.json()
    assert abs(float(data["normalized_annual_budget_usd"]) - 24000.0) <= 0.01
    assert data["display_currency"] == "USD"


def test_t1_f7_04_api_eur_annual_fx_normalization(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            budget_amount=20000, budget_period="annual", currency="EUR"
        ),
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["display_currency"] == "EUR"
    eur_rate = float(data["fx_rates"]["EUR"])
    assert eur_rate > 0
    expected_usd = round(20000.0 / eur_rate, 2)
    assert abs(float(data["normalized_annual_budget_usd"]) - expected_usd) <= 0.05


def test_t1_f7_05_api_all_11_currencies_supported(
    api_client: httpx.Client,
) -> None:
    for cur in CURRENCIES:
        resp = api_client.post(
            "/api/recommendations",
            json=build_quiz_payload(
                grade_track="post-11th",
                budget_amount=25000,
                budget_period="annual",
                currency=cur,
            ),
        )
        assert resp.status_code == 200, f"Failed for currency {cur}"
        data = resp.json()
        assert data["display_currency"] == cur
        assert len(data["recommended_institutions"]) >= 1
        for inst_match in data["recommended_institutions"]:
            verify_cost_summary(inst_match["cost_summary"], expected_currency=cur, tolerance=0.05)


# ---------------------------------------------------------------------------
# F8: Quiz Step 5: Country, Language & Lifestyle Preferences (5 tests)
# ---------------------------------------------------------------------------


def test_t1_f8_01_ui_step5_preference_controls_present(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="start-quiz-btn"]').click()
    select_grade_track(page, "post-9th")
    for _ in range(4):
        page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-5"]').wait_for(state="visible")
    assert page.locator('[data-testid^="country-"]').count() >= 14
    assert page.locator('[data-testid^="lang-"]').count() >= 1
    assert page.locator('[data-testid^="lifestyle-"]').count() >= 8
    assert page.locator('[data-testid="strict-country-toggle"]').count() == 1
    assert page.locator('[data-testid="quiz-submit-btn"]').is_visible()


def test_t1_f8_02_ui_strict_country_filter_de_nl(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    complete_quiz_ui(
        page,
        grade_track="post-11th",
        countries=["DE", "NL"],
        lifestyle_tags=["low-tuition"],
        strict_country=True,
    )
    card_ids = collect_card_ids(page, "institution-card-")
    assert len(card_ids) >= 1
    for cid in card_ids:
        text = page.locator(f'[data-testid="institution-card-{cid}"]').inner_text().upper()
        assert re.search(r"\b(DE|NL|GERMANY|NETHERLANDS)\b", text)


def test_t1_f8_03_api_strict_country_jp_only(api_client: httpx.Client) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-9th",
            preferred_countries=["JP"],
            strict_country_filter=True,
        ),
    )
    assert resp.status_code == 200
    insts = resp.json()["recommended_institutions"]
    assert len(insts) >= 1
    for item in insts:
        assert extract_institution_country_code(item) == "JP"


def test_t1_f8_04_api_soft_country_preference_keeps_others(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-9th",
            preferred_countries=["JP"],
            strict_country_filter=False,
        ),
    )
    assert resp.status_code == 200
    insts = resp.json()["recommended_institutions"]
    countries = [extract_institution_country_code(item) for item in insts]
    assert "JP" in countries
    assert any(c != "JP" for c in countries)


def test_t1_f8_05_api_language_and_lifestyle_tags_filtering(
    api_client: httpx.Client,
) -> None:
    opts = api_client.get("/api/quiz/options").json()
    langs = extract_languages_from_options(opts)
    en_lang = next((x for x in langs if "en" in x.lower()), langs[0])
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-11th",
            preferred_languages=[en_lang],
            lifestyle_tags=["tech-hub", "english-friendly"],
        ),
    )
    assert resp.status_code == 200
    insts = resp.json()["recommended_institutions"]
    assert len(insts) >= 1
    for item in insts:
        assert 0.0 <= float(item["score"]) <= 100.0
    top_matches_pref = False
    for item in insts[:3]:
        iid = extract_institution_id(item["institution"])
        detail = api_client.get(f"/api/institutions/{iid}").json()
        joined = flatten_strings(
            {
                "institution": detail["institution"],
                "country": detail["country"],
                "reasons": item.get("match_reasons", []),
            }
        ).lower()
        if (
            en_lang.lower() in joined
            or "english" in joined
            or "tech-hub" in joined
            or "english-friendly" in joined
        ):
            top_matches_pref = True
    assert top_matches_pref, (
        "Expected at least one top-3 institution matching language or lifestyle tags"
    )


# ---------------------------------------------------------------------------
# F9: Recommendation & Match Explanation Engine (6 tests)
# ---------------------------------------------------------------------------


def test_t1_f9_01_api_post_9th_stem_match_reasons_and_scores(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-9th",
            subject_overrides={"mathematics": (5, 5), "computer_science": (5, 5)},
            preferred_activities=["robotics_coding"],
        ),
    )
    assert resp.status_code == 200
    insts = resp.json()["recommended_institutions"]
    assert len(insts) >= 1
    for item in insts:
        assert 0.0 <= float(item["score"]) <= 100.0
        assert isinstance(item["match_reasons"], list) and len(item["match_reasons"]) >= 1
        assert isinstance(item["caution_notes"], list)
        assert isinstance(item["top_majors"], list) and len(item["top_majors"]) >= 1
        verify_cost_summary(item["cost_summary"], expected_currency="USD")


def test_t1_f9_02_api_post_11th_bio_sorted_descending(
    api_client: httpx.Client,
) -> None:
    r9 = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-9th",
            subject_overrides={"mathematics": (5, 5), "computer_science": (5, 5)},
        ),
    ).json()
    r11 = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-11th",
            subject_overrides={"biology": (5, 5), "chemistry": (4, 5)},
            preferred_activities=["research_olympiads", "volunteering_community"],
        ),
    ).json()
    insts_11 = r11["recommended_institutions"]
    assert len(insts_11) >= 1
    scores = [float(x["score"]) for x in insts_11]
    assert scores == sorted(scores, reverse=True)
    assert all(
        extract_institution_track(x["institution"]) == "post-11th" for x in insts_11
    )
    assert extract_major_id(r11["recommended_majors"][0]) != extract_major_id(
        r9["recommended_majors"][0]
    )


def test_t1_f9_03_api_business_economics_profile(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-11th",
            subject_overrides={"economics_business": (5, 5), "mathematics": (4, 4)},
            preferred_activities=["entrepreneurship", "debate_mun"],
        ),
    )
    assert resp.status_code == 200
    top3_text = flatten_strings(resp.json()["recommended_majors"][:3]).lower()
    assert any(
        kw in top3_text
        for kw in ("business", "econom", "finance", "fintech", "manage")
    )


def test_t1_f9_04_api_burnout_caution_notes_and_art_outranks(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(
            grade_track="post-11th",
            subject_overrides={"mathematics": (5, 1), "art_design": (3, 5)},
            preferred_activities=["art_media"],
        ),
    )
    assert resp.status_code == 200
    data = resp.json()
    notes_text = flatten_strings(data).lower()
    assert any(
        kw in notes_text
        for kw in ("enjoyment", "burnout", "low joy", "interest", "passion")
    )
    top_major_text = flatten_strings(data["recommended_majors"][0]).lower()
    assert any(kw in top_major_text for kw in ("art", "design", "media", "ux"))


def test_t1_f9_05_ui_results_display_majors_and_institutions(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    complete_quiz_ui(
        page,
        grade_track="post-9th",
        subject_ratings={"mathematics": (5, 5), "computer_science": (4, 5)},
        activities=["robotics_coding"],
    )
    page.locator('[data-testid="recommended-majors-list"]').wait_for(state="visible")
    page.locator('[data-testid="recommended-institutions-list"]').wait_for(
        state="visible"
    )
    cards = page.locator('[data-testid^="institution-card-"]')
    assert cards.count() >= 1
    first_txt = cards.first.inner_text()
    assert len(first_txt.strip()) > 20


def test_t1_f9_06_ui_results_live_filters_update_cards(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    complete_quiz_ui(
        page,
        grade_track="post-11th",
        budget_amount=60000,
        currency="USD",
    )
    cur_sel = page.locator('[data-testid="results-currency-select"]').first
    set_select_or_control(cur_sel, "EUR")
    budget_ctrl = page.locator(
        '[data-testid="results-budget-input"], [data-testid="results-budget-slider"]'
    ).first
    set_select_or_control(budget_ctrl, "15000")
    within_chk = page.locator('[data-testid="results-within-budget-only"]').first
    set_toggle(within_chk, True)
    page.wait_for_timeout(150)

    cards = page.locator('[data-testid^="institution-card-"]')
    for idx in range(min(cards.count(), 5)):
        txt = cards.nth(idx).inner_text()
        assert "EUR" in txt or "€" in txt


# ---------------------------------------------------------------------------
# F10: 5-Category Cost Accounting & Budget Fit (6 tests)
# ---------------------------------------------------------------------------


def test_t1_f10_01_api_all_institutions_5_category_usd_invariant(
    api_client: httpx.Client,
) -> None:
    resp = api_client.get("/api/institutions")
    assert resp.status_code == 200
    for item in resp.json()["items"]:
        verify_cost_summary(item["cost_summary"], expected_currency="USD")


def test_t1_f10_02_api_eur_5_category_scaling_invariant(
    api_client: httpx.Client,
) -> None:
    inst_resp = api_client.get("/api/institutions", params={"currency": "EUR"})
    assert inst_resp.status_code == 200
    for item in inst_resp.json()["items"]:
        verify_cost_summary(item["cost_summary"], expected_currency="EUR", tolerance=0.05)

    rec_resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(currency="EUR", budget_amount=20000),
    )
    assert rec_resp.status_code == 200
    rec_data = rec_resp.json()
    eur_rate = float(rec_data["fx_rates"]["EUR"])
    for match in rec_data["recommended_institutions"]:
        cs = match["cost_summary"]
        verify_cost_summary(cs, expected_currency="EUR", tolerance=0.05)
        expected_disp = round(float(cs["annual_usd"]["annual_total"]) * eur_rate, 2)
        assert abs(float(cs["display"]["annual_total"]) - expected_disp) <= 1.0


def test_t1_f10_03_api_budget_fit_classifications(
    api_client: httpx.Client,
) -> None:
    generous = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(budget_amount=150000, currency="USD"),
    ).json()
    for m in generous["recommended_institutions"]:
        if float(m["cost_summary"]["annual_usd"]["annual_total"]) <= 150000:
            assert m["cost_summary"]["budget_fit"] == "within_budget"

    modest = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(budget_amount=10000, currency="USD"),
    ).json()
    for m in modest["recommended_institutions"]:
        total = float(m["cost_summary"]["annual_usd"]["annual_total"])
        fit = m["cost_summary"]["budget_fit"]
        if total <= 10000:
            assert fit == "within_budget"
        elif total <= 11500:
            assert fit in {"stretch", "over_budget"}
        else:
            assert fit == "over_budget"


def test_t1_f10_04_api_budget_delta_and_notes_present(
    api_client: httpx.Client,
) -> None:
    resp = api_client.post(
        "/api/recommendations",
        json=build_quiz_payload(budget_amount=22000, currency="USD"),
    )
    assert resp.status_code == 200
    for m in resp.json()["recommended_institutions"]:
        cs = m["cost_summary"]
        verify_cost_summary(cs, expected_currency="USD")
        expected_delta = round(22000.0 - float(cs["display"]["annual_total"]), 2)
        assert abs(float(cs["budget_delta_display"]) - expected_delta) <= 0.1


def test_t1_f10_05_api_detail_gbp_monthly_budget_query(
    api_client: httpx.Client,
) -> None:
    first_id = extract_institution_id(
        api_client.get("/api/institutions").json()["items"][0]["institution"]
    )
    resp = api_client.get(
        f"/api/institutions/{first_id}",
        params={"currency": "GBP", "budget_amount": 2000, "budget_period": "monthly"},
    )
    assert resp.status_code == 200
    cs = resp.json()["cost_summary"]
    verify_cost_summary(cs, expected_currency="GBP", tolerance=0.05)
    expected_delta = round(24000.0 - float(cs["display"]["annual_total"]), 2)
    assert abs(float(cs["budget_delta_display"]) - expected_delta) <= 0.1


def test_t1_f10_06_ui_detail_modal_5_category_cost_section(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="nav-explorer"]').click()
    page.locator('[data-testid="explorer-view"]').wait_for(state="visible")
    modal = open_detail_modal_from_card(
        page, page.locator('[data-testid^="explorer-card-"]').first
    )
    cost_sec = ensure_modal_section_visible(
        modal, "detail-cost-section", ("cost", "budget", "fee")
    )
    text = cost_sec.inner_text().lower()
    assert "tuition" in text
    assert "travel" in text or "commute" in text
    assert "food" in text
    assert "entertainment" in text
    assert "activit" in text
    assert "annual" in text
    assert "monthly" in text
    assert any(ch.isdigit() for ch in text)
    close_detail_modal(page)


# ---------------------------------------------------------------------------
# F11: Timing, Requirements & Schedule Breakdown (6 tests)
# ---------------------------------------------------------------------------


def test_t1_f11_01_api_post_9th_schedule_details_complete(
    api_client: httpx.Client,
) -> None:
    inst_id = extract_institution_id(
        api_client.get("/api/institutions", params={"grade_track": "post-9th"})
        .json()["items"][0]["institution"]
    )
    detail = api_client.get(f"/api/institutions/{inst_id}").json()
    sched = extract_schedule(detail["institution"])
    verify_schedule_details(sched)
    assert len(sched["when_it_takes_place"]["daily_schedule"]) >= 3
    assert len(sched["when_it_takes_place"]["admissions_timeline"]) >= 3


def test_t1_f11_02_api_post_11th_schedule_details_complete(
    api_client: httpx.Client,
) -> None:
    inst_id = extract_institution_id(
        api_client.get("/api/institutions", params={"grade_track": "post-11th"})
        .json()["items"][0]["institution"]
    )
    detail = api_client.get(f"/api/institutions/{inst_id}").json()
    sched = extract_schedule(detail["institution"])
    verify_schedule_details(sched)


def test_t1_f11_03_api_admissions_timeline_across_5_countries(
    api_client: httpx.Client,
) -> None:
    for code in ("US", "DE", "JP", "GB", "SG"):
        items = api_client.get("/api/institutions", params={"country": code}).json()[
            "items"
        ]
        assert len(items) >= 1
        inst_id = extract_institution_id(items[0]["institution"])
        detail = api_client.get(f"/api/institutions/{inst_id}").json()
        sched = extract_schedule(detail["institution"])
        verify_schedule_details(sched)


def test_t1_f11_04_ui_detail_modal_post_9th_schedule_section(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="nav-explorer"]').click()
    set_select_or_control(
        page.locator('[data-testid="explorer-track-select"]').first, "post-9th"
    )
    page.wait_for_timeout(150)
    modal = open_detail_modal_from_card(
        page, page.locator('[data-testid^="explorer-card-"]').first
    )
    sched_sec = ensure_modal_section_visible(
        modal, "detail-schedule-section", ("schedule", "timing", "requirement")
    )
    txt = sched_sec.inner_text().lower()
    assert len(txt.strip()) > 40
    assert "undefined" not in txt
    assert any(kw in txt for kw in ("guardian", "age", "minor", "parent"))
    close_detail_modal(page)


def test_t1_f11_05_ui_detail_modal_post_11th_schedule_section(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="nav-explorer"]').click()
    set_select_or_control(
        page.locator('[data-testid="explorer-track-select"]').first, "post-11th"
    )
    page.wait_for_timeout(150)
    modal = open_detail_modal_from_card(
        page, page.locator('[data-testid^="explorer-card-"]').first
    )
    sched_sec = ensure_modal_section_visible(
        modal, "detail-schedule-section", ("schedule", "timing", "requirement")
    )
    txt = sched_sec.inner_text().lower()
    assert len(txt.strip()) > 40
    assert "undefined" not in txt
    assert any(kw in txt for kw in ("require", "prerequisit", "visa", "calendar"))
    close_detail_modal(page)


def test_t1_f11_06_ui_detail_modal_close_button(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="nav-explorer"]').click()
    open_detail_modal_from_card(
        page, page.locator('[data-testid^="explorer-card-"]').first
    )
    close_detail_modal(page)
    assert page.locator('[data-testid="explorer-view"]').is_visible()


# ---------------------------------------------------------------------------
# F12: Interactive Explorer & Live Filtering (6 tests)
# ---------------------------------------------------------------------------


def test_t1_f12_01_api_explorer_combo_track_country_currency_budget(
    api_client: httpx.Client,
) -> None:
    resp = api_client.get(
        "/api/institutions",
        params={
            "grade_track": "post-9th",
            "country": "DE",
            "currency": "EUR",
            "max_budget": 40000,
            "budget_period": "annual",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["currency"] == "EUR"
    for item in data["items"]:
        assert extract_institution_track(item["institution"]) == "post-9th"
        assert extract_institution_country_code(item) == "DE"
        assert float(item["cost_summary"]["display"]["annual_total"]) <= 40000.0


def test_t1_f12_02_api_explorer_language_and_lifestyle_filter(
    api_client: httpx.Client,
) -> None:
    opts = api_client.get("/api/quiz/options").json()
    langs = extract_languages_from_options(opts)
    en_lang = next((x for x in langs if "en" in x.lower()), langs[0])
    resp = api_client.get(
        "/api/institutions",
        params={"language": en_lang, "lifestyle": "tech-hub"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 1
    for item in data["items"]:
        assert "tech-hub" in flatten_strings(item["institution"]).lower()


def test_t1_f12_03_api_explorer_text_search_query(
    api_client: httpx.Client,
) -> None:
    all_items = api_client.get("/api/institutions").json()["items"]
    sample_name = extract_institution_name(all_items[0]["institution"])
    query_tok = sample_name.split()[0]
    resp = api_client.get("/api/institutions", params={"q": query_tok})
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 1
    for item in data["items"]:
        assert query_tok.lower() in flatten_strings(item).lower()


def test_t1_f12_04_ui_explorer_track_and_country_filter(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="nav-explorer"]').click()
    page.locator('[data-testid="explorer-view"]').wait_for(state="visible")
    initial_count = page.locator('[data-testid^="explorer-card-"]').count()
    assert initial_count >= 28

    set_select_or_control(
        page.locator('[data-testid="explorer-track-select"]').first, "post-11th"
    )
    set_select_or_control(
        page.locator('[data-testid="explorer-country-select"]').first, "GB"
    )
    page.wait_for_timeout(150)
    filtered_count = page.locator('[data-testid^="explorer-card-"]').count()
    assert 1 <= filtered_count < initial_count


def test_t1_f12_05_ui_explorer_budget_currency_activity_search(
    page: Page, server_url: str, api_client: httpx.Client
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="nav-explorer"]').click()
    page.locator('[data-testid="explorer-view"]').wait_for(state="visible")

    set_select_or_control(
        page.locator('[data-testid="explorer-currency-select"]').first, "EUR"
    )
    set_select_or_control(
        page.locator('[data-testid="explorer-max-budget"]').first, "80000"
    )
    set_select_or_control(
        page.locator('[data-testid="explorer-activity-select"]').first,
        "robotics_coding",
    )
    page.wait_for_timeout(150)
    cards = page.locator('[data-testid^="explorer-card-"]')
    assert cards.count() >= 1
    assert "EUR" in cards.first.inner_text() or "€" in cards.first.inner_text()

    first_id = collect_card_ids(page, "explorer-card-")[0]
    card_title = extract_card_heading(cards.first)
    inst_name = card_title or extract_institution_name(
        api_client.get(f"/api/institutions/{first_id}").json()["institution"]
    )
    alpha_words = re.findall(r"[A-Za-z]{5,}", inst_name)
    search_tok = max(alpha_words, key=len) if alpha_words else inst_name.split()[0]
    page.locator('[data-testid="explorer-search-input"]').fill(search_tok)
    page.wait_for_timeout(150)
    assert page.locator('[data-testid^="explorer-card-"]').count() >= 1


def test_t1_f12_06_ui_explorer_reset_restores_all_cards(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="nav-explorer"]').click()
    set_select_or_control(
        page.locator('[data-testid="explorer-country-select"]').first, "JP"
    )
    page.wait_for_timeout(150)
    assert page.locator('[data-testid^="explorer-card-"]').count() < 28

    page.locator('[data-testid="explorer-reset-btn"]').click()
    page.wait_for_timeout(150)
    assert page.locator('[data-testid^="explorer-card-"]').count() >= 28


# ---------------------------------------------------------------------------
# F13: Live External Enrichment & Fallback (5 tests)
# ---------------------------------------------------------------------------


def test_t1_f13_01_api_health_offline_mode(api_client: httpx.Client) -> None:
    resp = api_client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["offline_mode"] is True
    assert data["data_freshness"] == "builtin_fallback"
    assert {"fx", "directory", "country"}.issubset(set(data["providers"].keys()))


def test_t1_f13_02_api_detail_enrichment_schema_offline(
    api_client: httpx.Client,
) -> None:
    inst_id = extract_institution_id(
        api_client.get("/api/institutions").json()["items"][0]["institution"]
    )
    resp = api_client.get(f"/api/institutions/{inst_id}")
    assert resp.status_code == 200
    enrichment = resp.json()["enrichment"]
    assert isinstance(enrichment["official_domains"], list)
    assert isinstance(enrichment["official_web_pages"], list)
    assert enrichment["worldbank_income_level"] is None or isinstance(
        enrichment["worldbank_income_level"], str
    )
    assert enrichment["data_freshness"] == "builtin_fallback"


def test_t1_f13_03_api_quiz_options_and_countries_offline_fx(
    api_client: httpx.Client,
) -> None:
    opts = api_client.get("/api/quiz/options").json()
    assert opts["data_freshness"] == "builtin_fallback"
    fx = opts["fx_rates"]
    assert float(fx["USD"]) == 1.0
    for cur in CURRENCIES:
        assert float(fx[cur]) > 0.0

    countries = api_client.get("/api/countries").json()
    assert countries["data_freshness"] == "builtin_fallback"
    assert countries["total"] >= 14


def test_t1_f13_04_ui_data_freshness_badge_visible(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    badge = page.locator('[data-testid="data-freshness-badge"]').first
    assert badge.is_visible()
    assert len(badge.inner_text().strip()) > 0


def test_t1_f13_05_api_isolated_non_offline_server_healthy(
    isolated_server: Callable[
        [dict[str, str] | None], contextlib.AbstractContextManager[str]
    ],
) -> None:
    with (
        isolated_server({"UF_OFFLINE_MODE": "0"}) as url,
        httpx.Client(base_url=url, timeout=10.0, trust_env=False) as client,
    ):
        resp = client.get("/api/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"
        assert data["offline_mode"] is False
        assert data["data_freshness"] in VALID_FRESHNESS


# ---------------------------------------------------------------------------
# F14: Shortlist / Side-by-Side Comparison (5 tests)
# ---------------------------------------------------------------------------


def test_t1_f14_01_ui_bookmark_two_and_compare(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="nav-explorer"]').click()
    ids = collect_card_ids(page, "explorer-card-")[:2]
    assert len(ids) == 2
    names: dict[str, str | None] = {}
    for iid in ids:
        names[iid] = extract_card_heading(
            page.locator(f'[data-testid="explorer-card-{iid}"]').first
        )
        page.locator(f'[data-testid="shortlist-toggle-{iid}"]').first.click()

    page.locator('[data-testid="nav-compare"]').click()
    compare_view = page.locator('[data-testid="compare-view"]')
    compare_view.wait_for(state="visible")
    txt = compare_view.inner_text()
    assert len(txt.strip()) > 30
    for iid in ids:
        assert_institution_in_compare_view(page, iid, names[iid])


def test_t1_f14_02_ui_bookmark_three_and_inspect_costs(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="nav-explorer"]').click()
    ids = collect_card_ids(page, "explorer-card-")[:3]
    assert len(ids) == 3
    names: dict[str, str | None] = {}
    for iid in ids:
        names[iid] = extract_card_heading(
            page.locator(f'[data-testid="explorer-card-{iid}"]').first
        )
        page.locator(f'[data-testid="shortlist-toggle-{iid}"]').first.click()

    page.locator('[data-testid="nav-compare"]').click()
    compare_view = page.locator('[data-testid="compare-view"]')
    compare_view.wait_for(state="visible")
    txt = compare_view.inner_text().lower()
    assert "tuition" in txt
    for iid in ids:
        assert_institution_in_compare_view(page, iid, names[iid])


def test_t1_f14_03_ui_shortlist_persists_across_reload(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="nav-explorer"]').click()
    ids = collect_card_ids(page, "explorer-card-")[:2]
    names: dict[str, str | None] = {}
    for iid in ids:
        names[iid] = extract_card_heading(
            page.locator(f'[data-testid="explorer-card-{iid}"]').first
        )
        page.locator(f'[data-testid="shortlist-toggle-{iid}"]').first.click()

    page.reload(wait_until="domcontentloaded")
    page.locator('[data-testid="nav-compare"]').wait_for(state="visible")
    page.locator('[data-testid="nav-compare"]').click()
    page.locator('[data-testid="compare-view"]').wait_for(state="visible")
    for iid in ids:
        assert_institution_in_compare_view(page, iid, names[iid])


def test_t1_f14_04_ui_unbookmark_removes_from_compare(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="nav-explorer"]').click()
    ids = collect_card_ids(page, "explorer-card-")[:2]
    names: dict[str, str | None] = {}
    for iid in ids:
        names[iid] = extract_card_heading(
            page.locator(f'[data-testid="explorer-card-{iid}"]').first
        )
        page.locator(f'[data-testid="shortlist-toggle-{iid}"]').first.click()
    page.locator(f'[data-testid="shortlist-toggle-{ids[0]}"]').first.click()

    page.locator('[data-testid="nav-compare"]').click()
    page.locator('[data-testid="compare-view"]').wait_for(state="visible")
    assert_institution_not_in_compare_view(page, ids[0], names[ids[0]])
    assert_institution_in_compare_view(page, ids[1], names[ids[1]])


def test_t1_f14_05_ui_shortlist_sync_across_results_and_explorer(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    complete_quiz_ui(page, grade_track="post-9th")
    res_ids = collect_card_ids(page, "institution-card-")
    assert len(res_ids) >= 1
    id_from_results = res_ids[0]
    name_from_results = extract_card_heading(
        page.locator(f'[data-testid="institution-card-{id_from_results}"]').first
    )
    page.locator(f'[data-testid="shortlist-toggle-{id_from_results}"]').first.click()

    page.locator('[data-testid="nav-explorer"]').click()
    exp_ids = collect_card_ids(page, "explorer-card-")
    id_from_explorer = next(x for x in exp_ids if x != id_from_results)
    name_from_explorer = extract_card_heading(
        page.locator(f'[data-testid="explorer-card-{id_from_explorer}"]').first
    )
    page.locator(
        f'[data-testid="shortlist-toggle-{id_from_explorer}"]'
    ).first.click()

    page.locator('[data-testid="nav-compare"]').click()
    page.locator('[data-testid="compare-view"]').wait_for(state="visible")
    assert_institution_in_compare_view(page, id_from_results, name_from_results)
    assert_institution_in_compare_view(page, id_from_explorer, name_from_explorer)


# ---------------------------------------------------------------------------
# F15: Quick Profile Presets (5 tests)
# ---------------------------------------------------------------------------


def test_t1_f15_01_api_quiz_options_provides_dual_track_presets(
    api_client: httpx.Client,
) -> None:
    presets = api_client.get("/api/quiz/options").json()["presets"]
    assert isinstance(presets, list) and len(presets) >= 2
    tracks = {flatten_strings(p).lower() for p in presets}
    assert any("post-9th" in t for t in tracks)
    assert any("post-11th" in t for t in tracks)


def test_t1_f15_02_ui_preset_9th_loads_cleanly(
    page: Page, server_url: str
) -> None:
    open_app(page, server_url)
    page.locator('[data-testid="preset-9th"]').first.click()
    wait_for_preset_transition(page)
    if page.locator('[data-testid="quiz-step-1"]').is_visible():
        assert is_toggle_active(page.locator('[data-testid="track-post-9th"]').first)
    else:
        assert page.locator('[data-testid="results-view"]').is_visible()


def test_t1_f15_03_ui_preset_11th_produces_post_11th_results(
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
    assert page.locator('[data-testid^="institution-card-"]').count() >= 1


def test_t1_f15_04_ui_preset_9th_remains_editable(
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
    set_subject_rating(page, "mathematics", 5, 5)
    assert (
        get_rating_value(
            page.locator('[data-testid="subject-mathematics-knowledge"]').first
        )
        == "5"
    )


def test_t1_f15_05_ui_preset_9th_edit_budget_updates_results(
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
    fill_budget_step(page, 18000, "annual", "EUR")
    page.locator('[data-testid="quiz-next-btn"]').click()
    page.locator('[data-testid="quiz-step-5"]').wait_for(state="visible")
    page.locator('[data-testid="quiz-submit-btn"]').click()
    page.locator('[data-testid="results-view"]').wait_for(state="visible")
    cards = page.locator('[data-testid^="institution-card-"]')
    assert cards.count() >= 1
    assert "EUR" in cards.first.inner_text() or "€" in cards.first.inner_text()
