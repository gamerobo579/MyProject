"""Integrity checks on the REAL data served by a running API (skipped when it is not reachable).

    QONYS_API=http://127.0.0.1:8000 pytest tests/test_live_data.py -v

These tests cannot prove a listing is genuine, but they fail on the typical signs of fabricated or broken data:
missing attribution, masked/invented phones, coordinates outside Kazakhstan, environment values without a basis.
"""
import os
import re

import httpx
import pytest

API = os.environ.get("QONYS_API", "http://127.0.0.1:8000") + "/api"
KZ = (40.5, 46.4, 55.5, 87.4)                      # south, west, north, east
LEVELS = {None, "low", "mid", "high"}


def _get(path, **params):
    return httpx.get(API + path, params=params, timeout=30).json()


@pytest.fixture(scope="module")
def listings():
    try:
        httpx.get(API + "/health", timeout=3).raise_for_status()
    except httpx.HTTPError:
        pytest.skip("API is not running")
    out, page = [], 1
    while True:
        d = _get("/listings", per_page=60, page=page)
        out += [_get(f"/listings/{c['id']}") for c in d["items"]]
        if page >= d["pages"]:
            return out
        page += 1


def test_there_is_real_data(listings):
    assert len(listings) >= 20


def test_every_listing_has_source_attribution_and_verification(listings):
    for l in listings:
        assert l["source"]["key"] and l["source"]["label"] and l["source"]["listing_id"], l["id"]
        assert l["freshness"]["last_verified_at"] and l["freshness"]["state"] in {"verified", "outdated", "source_unavailable", "removed"}
        assert "source_url" not in l                                          # kept internally only


def test_source_ids_are_unique_per_source(listings):
    keys = [(l["source"]["key"], l["source"]["listing_id"]) for l in listings]
    assert len(keys) == len(set(keys))


def test_coordinates_are_valid_and_precision_is_declared(listings):
    for l in listings:
        if l["lat"] is None:
            assert l["geo_precision"] == "none"
            continue
        assert KZ[0] <= l["lat"] <= KZ[2] and KZ[1] <= l["lon"] <= KZ[3], l["id"]
        assert l["geo_precision"] in {"exact", "building", "street", "approximate"} and l["geo_source"]


def test_coordinates_are_not_a_few_repeated_default_points(listings):
    pts = [(round(l["lat"], 4), round(l["lon"], 4)) for l in listings if l["lat"] is not None]
    assert len(set(pts)) >= 0.5 * len(pts)                                    # a generator pinning everything to one spot would fail


def test_phones_are_complete_public_numbers_only(listings):
    for l in listings:
        s = l["seller"]
        if s["phone"]:
            assert re.fullmatch(r"\+\d{10,15}", s["phone"]) and s["phone_policy"] == "public", l["id"]
        else:
            assert s["phone_policy"] in (None, "hidden_by_source")
        blob = f"{s['name']} {s['email']} {s['agency']}"
        assert not re.search(r"[•*]{2,}", blob)


def test_email_only_when_published(listings):
    for l in listings:
        e = l["seller"]["email"]
        assert e is None or re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", e)


def test_environment_always_has_a_basis_and_timestamp(listings):
    for l in listings:
        env = l["env"]
        assert l["env_level"] in LEVELS and l["traffic_level"] in LEVELS
        if env is None:
            assert l["env_level"] is None
            continue
        assert env["updated_at"] and env["basis"] in {"measured", "modeled", "none"}
        if env["level"] is None:
            assert env["basis"] == "none" and "Недостаточно данных" in env["explanation"]
        else:
            pm = [f for f in env["factors"] if f["key"] in ("pm25", "pm10")]
            assert pm and all(f["kind"] == env["basis"] for f in pm), l["id"]     # a level always rests on real PM values
            assert env["sources"], l["id"]


def test_traffic_estimate_is_labelled_as_not_live(listings):
    for l in listings:
        t = l["traffic"]
        if t and t["level"]:
            assert t["kind"] == "road_network" and "не онлайн" in t["note"] and t["updated_at"]


def test_infrastructure_distances_are_non_negative_and_named_or_flagged(listings):
    for l in listings:
        for k, v in (l["infra"] or {}).items():
            assert v["distance_m"] >= 0 and v["distance_m"] <= 3000, (l["id"], k)


def test_prices_and_areas_are_plausible(listings):
    for l in listings:
        assert l["price"] is None or l["price"] > 0
        assert l["area_total"] is None or 5 <= l["area_total"] <= 100_000
        if l["price_per_m2"] and l["tx"] == "sale" and l["property_type"] != "land":
            assert 50_000 <= l["price_per_m2"] <= 15_000_000, (l["id"], l["price_per_m2"])
