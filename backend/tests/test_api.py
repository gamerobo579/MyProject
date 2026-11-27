"""HTTP API: every filter must change the result, details/compare/map/favourites/auth must behave, no source URL leaks."""
from datetime import timedelta

import pytest
from sqlalchemy import select

from app.database.session import SessionLocal
from app.models import Listing, SourceState
from app.models.listing import utcnow


def ids(client, **params) -> set[str]:
    r = client.get("/api/listings", params={**params, "per_page": 60})
    assert r.status_code == 200, r.text
    return {i["source"]["listing_id"] for i in r.json()["items"]}


# ---- every filter group of the spec actually narrows the results (fixture: 6 listings, T-1..T-6) ------------------
@pytest.mark.parametrize("params,expected", [
    ({}, {"T-1", "T-2", "T-3", "T-4", "T-5", "T-6"}),
    ({"tx": "sale"}, {"T-1", "T-2", "T-3", "T-6"}),
    ({"tx": "rent_long"}, {"T-4"}),
    ({"tx": "rent_short"}, {"T-5"}),
    ({"tx": ["rent_long", "rent_short"]}, {"T-4", "T-5"}),
    ({"type": "house"}, {"T-3"}),
    ({"type": ["house", "apartment"], "tx": "sale"}, {"T-1", "T-2", "T-3", "T-6"}),
    ({"type": "land"}, set()),
    ({"city": "Астана"}, {"T-2", "T-5"}),
    ({"district": "Медеуский район"}, {"T-1"}),
    ({"street": "тестовая"}, {"T-1"}),
    ({"price_min": 40_000_000, "price_max": 60_000_000}, {"T-1", "T-6"}),     # T-6 is 100 000 USD = 50 M ₸ at rate 500
    ({"ppm_max": 900_000}, {"T-1", "T-2", "T-3", "T-4", "T-5"}),                # T-6 is 909 091 ₸/m²
    ({"rooms": 2}, {"T-1", "T-6"}),
    ({"rooms": [1, 2]}, {"T-1", "T-2", "T-5", "T-6"}),
    ({"rooms": 5}, {"T-3"}),                                                  # "5+" means five or more
    ({"area_min": 50, "area_max": 100}, {"T-1", "T-4", "T-6"}),
    ({"kitchen_min": 10}, {"T-1"}),
    ({"floor_min": 5}, {"T-4", "T-5", "T-6"}),
    ({"not_first": 1}, {"T-1", "T-4", "T-5", "T-6"}),
    ({"not_last": 1}, {"T-1", "T-2", "T-4", "T-5"}),                          # T-6 is on its top floor, T-3 has no floor
    ({"floors_min": 10}, {"T-4", "T-6"}),
    ({"year_min": 2010}, {"T-1"}),
    ({"material": "brick"}, {"T-1"}),
    ({"material": "panel"}, {"T-2"}),
    ({"bathroom": "separate"}, {"T-1"}),
    ({"balcony": 1}, {"T-1"}),
    ({"furniture": 1}, {"T-4"}),
    ({"parking": 1}, {"T-4"}),
    ({"elevator": 1}, {"T-1"}),
    ({"seller": "owner"}, {"T-2", "T-3", "T-4"}),
    ({"seller": "agency"}, {"T-1"}),
    ({"seller": "agent"}, {"T-5"}),
    ({"seller": "developer"}, {"T-6"}),
    ({"env": "high"}, {"T-1", "T-5"}),
    ({"env": ["low", "mid"]}, {"T-2", "T-4", "T-6"}),
    ({"env": "na"}, {"T-3"}),                                                 # no data is its own, explicit level
    ({"traffic": "low"}, {"T-1", "T-6"}),
    ({"traffic": "high"}, {"T-2"}),
    ({"source": "testfeed"}, {"T-1", "T-2", "T-3", "T-4", "T-5", "T-6"}),
    ({"source": "krisha"}, set()),
    ({"q": "парк"}, {"T-1"}),
    ({"q": "парк", "tx": "rent_long"}, set()),                                # filters combine with AND
    ({"bbox": "43.0,76.0,43.3,77.0"}, {"T-1", "T-3", "T-4", "T-6"}),          # map area (T-3 sits at the stubbed geocode)
])
def test_filter_results(seeded, client, params, expected):
    assert ids(client, **params) == expected


def test_usd_filter_uses_the_national_bank_rate(seeded, client):
    # rate 500 ₸/$: 50–150 thousand dollars = 25–75 M ₸ → T-1 (50 M ₸), T-2 (30 M ₸), T-6 (100 000 USD = 50 M ₸)
    assert ids(client, currency="USD", price_min=50_000, price_max=150_000, tx="sale") == {"T-1", "T-2", "T-6"}
    assert ids(client, currency="USD", price_min=150_000, tx="sale") == {"T-3"}        # 120 M ₸ = 240 000 USD
    assert ids(client, currency="USD", price_max=60_000, tx="sale") == {"T-2"}         # 30 M ₸ = 60 000 USD


def test_total_matches_returned_items_and_paginates(seeded, client):
    r = client.get("/api/listings", params={"per_page": 4, "page": 1}).json()
    r2 = client.get("/api/listings", params={"per_page": 4, "page": 2}).json()
    assert r["total"] == r2["total"] == 6 and r["pages"] == 2 and len(r["items"]) == 4 and len(r2["items"]) == 2
    assert not {i["id"] for i in r["items"]} & {i["id"] for i in r2["items"]}


def test_sorting(seeded, client):
    def order(sort):
        return [i["source"]["listing_id"] for i in client.get("/api/listings", params={"sort": sort, "per_page": 60}).json()["items"]]
    price = lambda sid: next(i["price_kzt"] for i in client.get("/api/listings", params={"per_page": 60}).json()["items"] if i["source"]["listing_id"] == sid)  # noqa: E731
    asc, desc = order("price_asc"), order("price_desc")
    assert [price(s) for s in asc] == sorted(price(s) for s in asc)
    assert [price(s) for s in desc] == sorted((price(s) for s in desc), reverse=True)
    assert order("env")[:2] == ["T-1", "T-5"] or set(order("env")[:2]) == {"T-1", "T-5"}   # best air first
    assert order("env")[-1] == "T-3"                                                       # no data last
    assert order("traffic")[-1] == "T-3"
    assert order("area_desc")[0] == "T-3"


@pytest.mark.parametrize("bad", [{"per_page": 500}, {"page": 0}, {"tx": "bogus"}, {"bbox": "1,2,3"}, {"bbox": "5,5,1,1"},
                                 {"price_min": -1}, {"rooms": 99}, {"sort": "random"}, {"nonsense": 1}, {"year_min": 1500}])
def test_invalid_input_is_rejected(seeded, client, bad):
    assert client.get("/api/listings", params=bad).status_code == 422


def test_response_never_exposes_the_source_url(seeded, client):
    body = client.get("/api/listings", params={"per_page": 60}).text + client.get("/api/listings/1").text
    assert "example.test/t" not in body and "source_url" not in body


def test_card_contract_and_attribution(seeded, client):
    items = client.get("/api/listings", params={"per_page": 60}).json()["items"]
    for it in items:
        assert it["source"]["key"] == "testfeed" and it["source"]["label"] == "testfeed"      # unregistered source: key is the label
        assert it["freshness"]["last_verified_at"] and it["freshness"]["state"] == "verified"
        assert {"phone", "phone_policy", "name", "type", "email", "agency"} <= set(it["seller"])
    t1 = next(i for i in items if i["source"]["listing_id"] == "T-1")
    assert t1["seller"]["phone"] == "+77000000001" and t1["seller"]["agency"] == "Тест Недвижимость"
    t2 = next(i for i in items if i["source"]["listing_id"] == "T-2")
    assert t2["seller"]["phone"] is None and t2["seller"]["phone_policy"] == "hidden_by_source"


def test_details_and_not_found(seeded, client):
    with SessionLocal() as db:
        lid = db.scalar(select(Listing.id).where(Listing.source_id == "T-1"))
    d = client.get(f"/api/listings/{lid}").json()
    assert d["area_kitchen"] == 12 and d["material"] == "brick" and d["build_year"] == 2015 and d["elevator"] is True
    assert len(d["images"]) == 2 and d["description"].startswith("Тестовое")
    assert client.get("/api/listings/999999").status_code == 404
    assert client.get("/api/listings/abc").status_code == 422


def test_similar_excludes_itself(seeded, client):
    with SessionLocal() as db:
        lid = db.scalar(select(Listing.id).where(Listing.source_id == "T-1"))
    sim = client.get(f"/api/listings/{lid}/similar").json()
    assert lid not in {i["id"] for i in sim} and all(i["tx"] == "sale" for i in sim)


def test_map_markers_only_real_coordinates(seeded, client):
    m = client.get("/api/listings/map").json()
    assert m["total"] == len(m["items"]) == 6                     # T-3 got a geocoded (approximate) point, none are invented
    by = {i["id"]: i for i in m["items"]}
    with SessionLocal() as db:
        t3 = db.scalar(select(Listing).where(Listing.source_id == "T-3"))
        t1 = db.scalar(select(Listing).where(Listing.source_id == "T-1"))
    assert by[t3.id]["approx"] is True and by[t1.id]["approx"] is False
    assert (by[t1.id]["lat"], by[t1.id]["lon"]) == (43.238, 76.945)
    inside = client.get("/api/listings/map", params={"bbox": "51.0,71.3,51.3,71.6"}).json()
    assert {i["id"] for i in inside["items"]} and all(51.0 <= i["lat"] <= 51.3 for i in inside["items"])


def test_listing_without_coordinates_is_not_on_the_map(db_clean, client):
    from tests.conftest import feed, ingest_items
    item = feed()[2]
    item.address = item.city = item.street = None
    ingest_items([item])
    assert client.get("/api/listings/map").json()["total"] == 0


def test_compare_and_batch(seeded, client):
    all_ids = [i["id"] for i in client.get("/api/listings", params={"per_page": 60}).json()["items"]]
    c = client.get("/api/listings/compare", params={"ids": ",".join(map(str, all_ids[:3]))}).json()
    assert [x["id"] for x in c] == all_ids[:3] and "infra" in c[0] and "env" in c[0]
    assert client.get("/api/listings/compare", params={"ids": ",".join(map(str, all_ids[:5]))}).status_code == 422   # max 4
    assert len(client.get("/api/listings/batch", params={"ids": f"{all_ids[0]},999999"}).json()) == 1


def test_removed_listing_leaves_search_but_stays_reachable(seeded, client):
    from tests.conftest import ingest_items
    ingest_items([], gone=["T-2"])
    assert "T-2" not in ids(client)
    with SessionLocal() as db:
        lid = db.scalar(select(Listing.id).where(Listing.source_id == "T-2"))
    d = client.get(f"/api/listings/{lid}").json()
    assert d["freshness"]["state"] == "removed" and d["freshness"]["status"] == "removed"


def test_freshness_states(seeded, client):
    """verified → outdated (old check) → source_unavailable (source's last attempt failed)."""
    with SessionLocal() as db:
        lid = db.scalar(select(Listing.id).where(Listing.source_id == "T-1"))
    state = lambda: client.get(f"/api/listings/{lid}").json()["freshness"]["state"]  # noqa: E731
    assert state() == "verified"
    with SessionLocal() as db:
        db.get(Listing, lid).last_verified_at = utcnow() - timedelta(hours=100)
        db.commit()
    assert state() == "outdated"
    with SessionLocal() as db:
        db.merge(SourceState(source="testfeed", last_attempt_at=utcnow(), last_error="HTTP 503"))
        db.commit()
    assert state() == "source_unavailable"
    with SessionLocal() as db:                                    # a listing verified AFTER the failed attempt is still fine
        db.get(Listing, lid).last_verified_at = utcnow() + timedelta(seconds=5)
        db.commit()
    assert state() == "verified"


def test_meta_reports_every_source_even_when_unavailable(seeded, client):
    m = client.get("/api/meta").json()
    states = {s["key"]: s["state"] for s in m["sources"]}
    assert states["krisha"] == "requires_authorization" and states["olx"] == "requires_authorization"
    assert "methodology" in m and m["usd_kzt"]["rate"] == 500.0


def test_facets(seeded, client):
    f = client.get("/api/facets").json()
    assert {c["name"] for c in f["cities"]} == {"Алматы", "Астана"}
    assert f["tx"]["sale"] == 4 and f["tx"]["rent_long"] == 1 and f["tx"]["rent_short"] == 1


# ---- accounts + saved listings ---------------------------------------------------------------------------------------
def test_favourites_require_login_then_persist(seeded, client):
    assert client.get("/api/favorites").status_code == 401
    r = client.post("/api/auth/register", json={"email": "User@Example.test", "password": "correct-horse", "name": "T"})
    assert r.status_code == 201
    auth = {"Authorization": f"Bearer {r.json()['token']}"}
    lid = client.get("/api/listings").json()["items"][0]["id"]
    assert client.put(f"/api/favorites/{lid}", headers=auth).status_code == 204
    assert client.put(f"/api/favorites/{lid}", headers=auth).status_code == 204             # idempotent
    assert client.get("/api/favorites", headers=auth).json()["ids"] == [lid]
    assert client.put("/api/favorites/999999", headers=auth).status_code == 404
    login = client.post("/api/auth/login", json={"email": "user@example.test", "password": "correct-horse"}).json()
    assert client.get("/api/favorites", headers={"Authorization": f"Bearer {login['token']}"}).json()["ids"] == [lid]
    assert client.delete(f"/api/favorites/{lid}", headers=auth).status_code == 204
    assert client.get("/api/favorites", headers=auth).json()["ids"] == []


def test_guest_favourites_merge_into_account(seeded, client):
    r = client.post("/api/auth/register", json={"email": "g@example.test", "password": "correct-horse"}).json()
    auth = {"Authorization": f"Bearer {r['token']}"}
    all_ids = [i["id"] for i in client.get("/api/listings").json()["items"]]
    merged = client.post("/api/favorites/merge", json={"ids": all_ids[:2] + [999999]}, headers=auth).json()
    assert set(merged["ids"]) == set(all_ids[:2])                                           # unknown ids dropped


def test_auth_validation(client):
    assert client.post("/api/auth/register", json={"email": "bad", "password": "correct-horse"}).status_code == 422
    assert client.post("/api/auth/register", json={"email": "a@example.test", "password": "short"}).status_code == 422
    client.post("/api/auth/register", json={"email": "dup@example.test", "password": "correct-horse"})
    assert client.post("/api/auth/register", json={"email": "dup@example.test", "password": "correct-horse"}).status_code == 409
    assert client.post("/api/auth/login", json={"email": "dup@example.test", "password": "wrong-password"}).status_code == 401
    assert client.get("/api/auth/me", headers={"Authorization": "Bearer garbage"}).status_code == 401


def test_admin_api_is_protected(client):
    assert client.post("/api/admin/sync/krisha").status_code == 403
    assert client.post("/api/admin/sync/krisha", headers={"X-Admin-Token": "wrong"}).status_code == 403
    r = client.post("/api/admin/sync/krisha", headers={"X-Admin-Token": "test-admin"})
    assert r.status_code == 200 and "skipped" in r.json()                                    # unconfigured source: skipped, not crashed
    assert client.post("/api/admin/sync/nope", headers={"X-Admin-Token": "test-admin"}).status_code == 404


def test_removed_publishing_endpoints(client):
    """The platform has no publishing system: there must be no way to create a listing through the API."""
    assert client.post("/api/listings", json={"title": "x"}).status_code in (404, 405)
    assert client.put("/api/listings/1", json={"title": "x"}).status_code in (404, 405)
    paths = client.get("/openapi.json").json()["paths"]
    assert not [p for p, ops in paths.items() if p.startswith("/api/listings") and {"post", "put", "patch", "delete"} & set(ops)]
