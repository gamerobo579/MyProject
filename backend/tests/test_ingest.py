"""Ingestion pipeline: phones, missing data, updates, removal, cross-source de-duplication, geocoding precision."""
from sqlalchemy import select

from app.database.session import SessionLocal
from app.integrations.base import SourceError
from app.integrations.feed import FeedAdapter, parse_json
from app.models import Listing
from app.services.normalize import dedup_key, split_phone
from tests.conftest import feed, ingest_items


def row(source_id: str, source: str = "testfeed") -> Listing:
    with SessionLocal() as db:
        return db.scalar(select(Listing).where(Listing.source == source, Listing.source_id == source_id))


def test_public_phone_is_normalised(db_clean):
    ingest_items(feed())
    assert row("T-1").seller_phone == "+77000000001"          # "+7 (700) 000-00-01"
    assert row("T-4").seller_phone == "+77010000004"          # "8 701 000 00 04"
    assert row("T-1").phone_policy == "public"


def test_masked_phone_is_never_completed(db_clean):
    ingest_items(feed())
    r = row("T-2")                                            # "+7 701 ••• 42 18"
    assert r.seller_phone is None and r.phone_policy == "hidden_by_source"


def test_missing_phone_stays_empty_and_nothing_is_invented(db_clean):
    ingest_items(feed())
    for sid in ("T-3", "T-6"):
        r = row(sid)
        assert r.seller_phone is None and r.seller_email is None and r.phone_policy is None
    assert row("T-1").seller_email == "agent@example.test"    # only what the feed published


def test_split_phone_cases():
    assert split_phone("+7 (777) 123-45-67") == ("+77771234567", None)
    assert split_phone("87771234567") == ("+77771234567", None)
    assert split_phone("7771234567") == ("+77771234567", None)
    assert split_phone("+7 777 ••• 45 67") == (None, "+7 777 ••• 45 67")
    assert split_phone("+7 777 *** 45 67")[0] is None
    assert split_phone("") == (None, None) and split_phone(None) == (None, None)
    assert split_phone("12345") == (None, None)


def test_source_identity_and_url_kept_internally(db_clean):
    ingest_items(feed())
    r = row("T-1")
    assert (r.source, r.source_id, r.source_url) == ("testfeed", "T-1", "https://example.test/t1")
    assert r.last_verified_at is not None and r.first_seen_at is not None and r.status == "active"


def test_reimport_updates_instead_of_duplicating(db_clean):
    first = ingest_items(feed())
    second = ingest_items(feed())
    assert first["new"] == 6 and second["new"] == 0 and second["updated"] == 6
    with SessionLocal() as db:
        assert db.query(Listing).count() == 6


def test_missing_value_never_erases_a_known_one(db_clean):
    ingest_items(feed())
    items = feed()
    items[0].seller_phone = None                              # later snapshot omits the phone
    items[0].price = 55_000_000                               # but the price changed
    ingest_items(items)
    r = row("T-1")
    assert r.price == 55_000_000 and r.seller_phone == "+77000000001"


def test_usd_price_converted_with_rate(db_clean):
    ingest_items(feed())
    r = row("T-6")
    assert (r.price, r.currency, r.price_kzt) == (100_000, "USD", 50_000_000)
    assert r.price_per_m2 == round(50_000_000 / 55)


def test_removed_listing_is_flagged_and_hidden(db_clean):
    ingest_items(feed())
    ingest_items([], gone=["T-2"])
    r = row("T-2")
    assert r.status == "removed" and r.removed_at is not None


def test_cross_source_duplicate_is_linked_and_hidden(db_clean):
    ingest_items(feed())
    twin = feed()[0]                                          # same flat published by another source
    twin.source, twin.source_id = "other", "X-9"
    ingest_items([twin], source="other")
    assert row("X-9", "other").duplicate_of == row("T-1").id
    assert row("T-1").duplicate_of is None


def test_dedup_key_needs_real_coordinates_and_area():
    assert dedup_key("sale", "apartment", None, None, 2, 60, 3) is None
    assert dedup_key("sale", "apartment", 43.2, 76.9, 2, None, 3) is None
    assert dedup_key("sale", "apartment", 43.2381, 76.9449, 2, 60.2, 3) == dedup_key("sale", "apartment", 43.2381, 76.9449, 2, 59.8, 3)


def test_listing_without_coordinates_is_geocoded_and_marked_approximate(db_clean):
    ingest_items(feed())
    r = row("T-3")                                            # stubbed geocoder answered "street"
    assert (r.geo_precision, r.geo_source) == ("street", "nominatim")
    assert row("T-1").geo_precision == "exact"                # coordinates from the source stay exact


def test_listing_without_address_or_coordinates_gets_no_location(db_clean):
    item = feed()[2]
    item.address = item.street = item.city = None
    item.source_id = "T-NOADDR"
    ingest_items([item])
    r = row("T-NOADDR")
    assert r.lat is None and r.lon is None and r.geo_precision == "none"


def test_json_feed_parser_and_empty_feed_guard():
    items = parse_json('[{"source_id":"J-1","source_url":"https://example.test/j1","title":"x","price":1000000}]', "jsonfeed")
    assert items[0].source == "jsonfeed" and items[0].seller_phone is None
    ad = FeedAdapter("t", "t.test", "", "a", "why")
    assert ad.status()["state"] == "requires_authorization"   # unconfigured source stays visibly disabled
    assert FeedAdapter("t", "t.test", "http://x", "a", "why").status()["state"] == "active"


def test_source_failure_is_an_error_not_a_crash():
    import asyncio

    import httpx
    from app.integrations.base import SyncContext
    from app.models.listing import utcnow

    async def drain():
        ad = FeedAdapter("t", "t.test", "http://127.0.0.1:9/unreachable.xml", "a", "why")
        async for _ in ad.sync(SyncContext(known={}, now=utcnow())):
            pass
    try:
        asyncio.run(drain())
    except SourceError as e:
        assert "unreachable" in str(e)
    else:  # pragma: no cover
        raise AssertionError("expected SourceError")
    assert httpx  # imported to make the failure mode explicit
