"""End-to-end feed path: what happens when krisha.kz/olx.kz grant a feed and KRISHA_FEED_URL is set.

A throw-away HTTP server serves the TEST fixture feed; the real production code path runs (adapter -> ingest -> DB -> API).
Covers: first import, phones/rentals appear, feed update removes a listing, outage keeps data but flags it, recovery.
"""
import asyncio
import http.server
import threading
from pathlib import Path

import pytest
from sqlalchemy import select

from app.config import get_settings
from app.database.session import SessionLocal
from app.models import Listing, SourceState
from app.services import ingest

FIXTURE = (Path(__file__).parent / "fixtures" / "feed.xml").read_text(encoding="utf8")


class Feed:
    """Mutable feed served over localhost HTTP."""
    def __init__(self):
        self.body, self.status = FIXTURE, 200
        feed = self

        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                self.send_response(feed.status)
                self.send_header("Content-Type", "application/xml; charset=utf-8")
                self.end_headers()
                self.wfile.write(feed.body.encode("utf8"))

            def log_message(self, *a):
                pass

        self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.url = f"http://127.0.0.1:{self.srv.server_port}/feed.xml"
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def drop(self, offer_id: str):
        import re
        self.body = re.sub(rf'<offer internal-id="{offer_id}">.*?</offer>', "", FIXTURE, flags=re.S)

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()


@pytest.fixture()
def feed_server(monkeypatch, db_clean):
    f = Feed()
    monkeypatch.setattr(get_settings(), "krisha_feed_url", f.url)
    yield f
    f.close()


def sync() -> dict:
    return asyncio.run(ingest.run_source("krisha"))


def rows() -> dict[str, Listing]:
    with SessionLocal() as db:
        return {r.source_id: r for r in db.scalars(select(Listing).where(Listing.source == "krisha"))}


def test_unconfigured_source_is_skipped_not_faked(client):
    assert get_settings().krisha_feed_url == ""
    assert asyncio.run(ingest.run_source("krisha"))["skipped"].startswith("Нужно письменное разрешение")
    assert rows() == {}


def test_feed_import_brings_phones_rentals_and_attribution(feed_server, client):
    res = sync()
    assert res["ok"] and res["new"] == 6 and res["error"] is None
    r = rows()
    assert r["T-1"].seller_phone == "+77000000001" and r["T-1"].phone_policy == "public"
    assert r["T-2"].seller_phone is None                                   # masked number is not completed
    assert {r["T-4"].tx, r["T-5"].tx} == {"rent_long", "rent_short"}
    cards = client.get("/api/listings", params={"source": "krisha", "per_page": 60}).json()["items"]
    assert len(cards) == 6 and {c["source"]["label"] for c in cards} == {"krisha.kz"}      # attribution = the registered label
    with_phone = [c for c in cards if c["seller"]["phone"]]
    assert {c["source"]["listing_id"] for c in with_phone} == {"T-1", "T-4", "T-5"}
    assert client.get("/api/listings", params={"tx": "rent_long", "source": "krisha"}).json()["total"] == 1
    st = client.get("/api/meta").json()["sources"]
    assert {s["key"]: s["state"] for s in st}["krisha"] == "active"


def test_second_run_updates_without_duplicates_and_removes_vanished(feed_server):
    sync()
    feed_server.drop("T-2")
    res = sync()
    assert res["ok"] and res["new"] == 0 and res["removed"] == 1 and res["updated"] == 5
    r = rows()
    assert len(r) == 6 and r["T-2"].status == "removed" and r["T-1"].status == "active"


def test_outage_keeps_data_flags_it_and_recovers(feed_server, client):
    sync()
    feed_server.status = 503
    res = sync()
    assert res["ok"] is False and "feed unreachable" in res["error"]
    assert len(rows()) == 6 and all(x.status == "active" for x in rows().values())         # nothing deleted or marked removed
    with SessionLocal() as db:
        assert "feed unreachable" in db.get(SourceState, "krisha").last_error
    c = client.get("/api/listings", params={"source": "krisha"}).json()["items"][0]
    assert c["freshness"]["state"] == "source_unavailable" and c["freshness"]["stale"]    # not presented as freshly confirmed
    other = asyncio.run(ingest.run_source("olx"))                                           # another source is unaffected
    assert "skipped" in other
    feed_server.status = 200
    assert sync()["ok"]
    assert client.get("/api/listings", params={"source": "krisha"}).json()["items"][0]["freshness"]["state"] == "verified"


def test_empty_feed_cannot_wipe_the_database(feed_server):
    sync()
    feed_server.body = '<?xml version="1.0"?><realty-feed></realty-feed>'
    res = sync()
    assert res["ok"] is False and "empty" in res["error"]
    assert all(x.status == "active" for x in rows().values())


def test_garbage_feed_is_a_recorded_error(feed_server):
    feed_server.body = "<html>maintenance"
    res = sync()
    assert res["ok"] is False and "cannot be parsed" in res["error"]
