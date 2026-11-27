"""Test harness. Runs against a throw-away SQLite file; nothing here touches the real database or the network.

The fixture feed (tests/fixtures/feed.xml) is TEST DATA: fake offers on example.test with obviously fake phone
numbers. It exists only to exercise the ingestion path (phones, masking, removal, de-duplication, filters).
"""
import asyncio
import os
import tempfile
from pathlib import Path

_tmp = tempfile.mkdtemp(prefix="qonys-test-")
# TEST_DATABASE_URL=postgresql://user:pass@host/db runs the very same suite on PostgreSQL (tables are dropped/recreated!)
os.environ.update(DATABASE_URL=os.environ.get("TEST_DATABASE_URL") or f"sqlite:///{_tmp}/test.db", SYNC_ENABLED="false", KORTER_ENABLED="false",
                  ADMIN_TOKEN="test-admin", SECRET_KEY="test-secret", KRISHA_FEED_URL="", OLX_FEED_URL="", EXTRA_FEEDS="")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.database.session import Base, SessionLocal, engine  # noqa: E402
from app.integrations.base import Gone, Upsert  # noqa: E402
from app.integrations.feed import FeedAdapter, parse_yrl  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Listing  # noqa: E402
from app.services import ingest  # noqa: E402

FIXTURES = Path(__file__).parent / "fixtures"
USD_RATE = 500.0


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """Every external call is stubbed: FX rate, geocoder, OSM."""
    async def fake_geocode(address, city=None):
        return {"lat": 43.25, "lon": 76.95, "precision": "street", "source": "nominatim"} if address else None
    monkeypatch.setattr(ingest, "geocode", fake_geocode)
    for mod in ("app.services.ingest", "app.api.listings", "app.api.meta"):
        monkeypatch.setattr(f"{mod}.usd_kzt", lambda db, _r=USD_RATE: {"rate": _r, "date": "01.01.2026", "source": "test"})


@pytest.fixture()
def db_clean():
    from app.api import meta
    meta._cache.clear()                    # /api/meta and /api/facets are cached in-process; never let one test see another's
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield


def feed(name: str = "feed.xml", source: str = "testfeed") -> list:
    return parse_yrl((FIXTURES / name).read_text(encoding="utf8"), source)


def ingest_items(items: list, source: str = "testfeed", gone: list[str] = ()) -> dict:
    """Push normalised listings through the real ingest code (upsert / dedup / removal)."""
    stats = {"new": 0, "updated": 0, "touched": 0, "removed": 0}
    adapter = FeedAdapter(source, f"{source}.test", "http://unused", "test", "test")

    async def events():
        for it in items:
            yield Upsert(it)
        for sid in gone:
            yield Gone(sid)

    async def run():
        with SessionLocal() as db:
            await ingest.apply_events(db, adapter, events(), stats)

    asyncio.run(run())
    return stats


@pytest.fixture()
def seeded(db_clean):
    """Fixture feed ingested + the derived (normally enrichment-computed) levels set for the filter tests."""
    ingest_items(feed())
    levels = {"T-1": ("high", "low"), "T-2": ("mid", "high"), "T-3": (None, None), "T-4": ("low", "mid"), "T-5": ("high", "mid"), "T-6": ("mid", "low")}
    with SessionLocal() as db:
        for row in db.query(Listing):
            row.env_level, row.traffic_level = levels.get(row.source_id, (None, None))
        db.commit()
    return SessionLocal


@pytest.fixture()
def client(db_clean):
    with TestClient(app) as c:
        yield c
