"""Persist adapter events: upsert, de-duplicate, mark removed, keep per-source health."""
from __future__ import annotations

import asyncio
import threading
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database.session import session_scope
from app.integrations import get_adapters
from app.integrations.base import Adapter, Gone, Known, NormalizedListing, SourceError, SyncContext, Touch, Upsert
from app.integrations.nbk import usd_kzt
from app.integrations.yandex import geocode
from app.models import Listing, SourceState, SyncRun
from app.models.listing import aware, utcnow
from app.services.normalize import dedup_key, split_phone, to_kzt

_locks: dict[str, threading.Lock] = {}


def _price_fields(row: Listing, usd: float | None) -> None:
    row.price_kzt = to_kzt(row.price, row.currency, usd)
    row.price_per_m2 = round(row.price_kzt / row.area_total) if row.price_kzt and row.area_total else None


def _apply(row: Listing, item: NormalizedListing, usd: float | None, now: datetime) -> None:
    data = item.model_dump()
    images = data.pop("images")
    phone_raw = data.pop("seller_phone")
    data.pop("phone_policy")
    for k, v in data.items():                      # a missing value never erases a known one
        if v is not None and v != {}:
            setattr(row, k, v)
    if images:
        row.images = images
        row.main_image = images[0].get("m") or images[0].get("s") or images[0].get("l")
    full, masked = split_phone(phone_raw)
    if full:
        row.seller_phone, row.phone_policy = full, "public"
    elif item.phone_policy or masked:
        row.seller_phone, row.phone_policy = None, item.phone_policy or "hidden_by_source"
    _price_fields(row, usd)
    row.address = row.address or ", ".join(x for x in (row.city, row.street, row.house_number) if x) or None
    row.search_text = " ".join(x for x in (row.title, row.address, row.district, row.neighborhood,
                                           (row.description or "")[:1000]) if x).lower()
    row.dedup_key = dedup_key(row.tx, row.property_type, row.lat, row.lon, row.rooms, row.area_total, row.floor)
    row.last_seen_at = row.last_verified_at = now
    row.status, row.removed_at = "active", None


def _link_duplicate(db: Session, row: Listing) -> None:
    """Cross-source duplicates point at the oldest record; they stay stored but are hidden from search."""
    if not row.dedup_key:
        return
    older = db.scalar(select(Listing).where(Listing.dedup_key == row.dedup_key, Listing.source != row.source,
                                            Listing.status == "active", Listing.duplicate_of.is_(None),
                                            Listing.id != row.id).order_by(Listing.first_seen_at).limit(1))
    row.duplicate_of = older.id if older and aware(older.first_seen_at) <= aware(row.first_seen_at) else None  # type: ignore[operator]


def _find(db: Session, source: str, source_id: str) -> Listing | None:
    return db.scalar(select(Listing).where(Listing.source == source, Listing.source_id == source_id))


async def apply_events(db: Session, adapter: Adapter, events, stats: dict) -> None:
    usd = (usd_kzt(db) or {}).get("rate")
    n = 0
    async for ev in events:
        now = utcnow()
        if isinstance(ev, Upsert):
            it = ev.item
            row = _find(db, it.source, it.source_id)
            if it.lat is None and it.address and (row is None or row.lat is None):   # place it, flagged by precision
                g = await geocode(it.address, it.city)
                if g:
                    it.lat, it.lon, it.geo_precision, it.geo_source = g["lat"], g["lon"], g["precision"], g["source"]
            if row is None:
                row = Listing(source=it.source, source_id=it.source_id, first_seen_at=now)
                db.add(row)
                stats["new"] += 1
            else:
                stats["updated"] += 1
                if it.lat is not None and (it.lat, it.lon) != (row.lat, row.lon):
                    row.enriched_at = None             # moved => environment must be recomputed
            _apply(row, it, usd, now)
            db.flush()
            _link_duplicate(db, row)
        elif isinstance(ev, Touch):
            row = _find(db, adapter.name, ev.source_id)
            if row and row.status == "active":
                for k, v in ev.fields.items():
                    if v is not None:
                        setattr(row, k, v)
                _price_fields(row, usd)
                row.last_seen_at = row.last_verified_at = now
                stats["touched"] += 1
        elif isinstance(ev, Gone):
            row = _find(db, adapter.name, ev.source_id)
            if row and row.status == "active":
                row.status, row.removed_at = "removed", now
                stats["removed"] += 1
        n += 1
        if n % 20 == 0:
            db.commit()
    db.commit()


async def run_source(name: str) -> dict:
    adapter = get_adapters().get(name)
    if adapter is None:
        raise KeyError(name)
    st = adapter.status()
    if st["state"] != "active":
        return {"source": name, "skipped": st["detail"]}
    lock = _locks.setdefault(name, threading.Lock())
    if not lock.acquire(blocking=False):
        return {"source": name, "skipped": "already running"}
    stats = {"new": 0, "updated": 0, "touched": 0, "removed": 0}
    try:
        with session_scope() as db:
            state = db.get(SourceState, name) or SourceState(source=name)
            db.add(state)
            run = SyncRun(source=name, started_at=utcnow())
            db.add(run)
            state.last_attempt_at = run.started_at
            db.commit()
            known = {r.source_id: Known(aware(r.last_verified_at), r.status, r.source_url)
                     for r in db.scalars(select(Listing).where(Listing.source == name))}
            error = None
            try:
                await apply_events(db, adapter, adapter.sync(SyncContext(known=known, now=utcnow())), stats)
            except SourceError as e:
                db.rollback()
                error = str(e)
            except Exception as e:                    # unexpected: record it, never crash the scheduler
                db.rollback()
                error = f"{type(e).__name__}: {e}"
            run.finished_at, run.ok, run.stats, run.error = utcnow(), error is None, stats, error
            state.last_stats = stats
            if error is None:
                state.last_success_at, state.last_error = run.finished_at, None
            else:
                state.last_error = error
            db.commit()
            return {"source": name, "ok": error is None, "error": error, **stats}
    finally:
        lock.release()


def run_source_blocking(name: str) -> dict:
    """Runs in a worker thread with its own event loop, so DB work never blocks the API loop."""
    return asyncio.run(run_source(name))


def source_counts(db: Session) -> dict[str, int]:
    rows = db.execute(select(Listing.source, func.count()).where(
        Listing.status == "active", Listing.duplicate_of.is_(None)).group_by(Listing.source))
    return {s: n for s, n in rows}
