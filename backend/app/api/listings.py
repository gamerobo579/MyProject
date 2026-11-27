from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select

from app.api.deps import DB
from app.integrations.nbk import usd_kzt
from app.models import Listing
from app.schemas.listing import CardOut, DetailOut, FilterQuery, Marker, MarkerPage, Page
from app.services import search as S
from app.services.enrich import surroundings_payload
from app.services.serialize import card, detail, labels, source_states

router = APIRouter(prefix="/listings", tags=["listings"])


def _rate(db) -> float | None:
    return (usd_kzt(db) or {}).get("rate")


def _search(db, f: FilterQuery):
    try:
        return S.search(db, f, _rate(db))
    except ValueError as e:
        raise HTTPException(422, "Курс USD сейчас недоступен — используйте тенге.") from e


@router.get("", response_model=Page)
def list_listings(f: FilterQuery, db: DB):
    rows, total = _search(db, f)
    states, lab = source_states(db), labels()
    return Page(items=[card(l, states, lab) for l in rows], total=total, page=f.page, per_page=f.per_page,
                pages=max(1, -(-total // f.per_page)))


@router.get("/map", response_model=MarkerPage)
def map_markers(f: FilterQuery, db: DB):
    try:
        rows, total = S.markers(db, f, _rate(db))
    except ValueError as e:
        raise HTTPException(422, "Курс USD сейчас недоступен — используйте тенге.") from e
    items = [Marker(id=r.id, lat=r.lat, lon=r.lon, price=r.price, currency=r.currency, rooms=r.rooms, area=r.area_total,
                    env=r.env_level, traffic=r.traffic_level, approx=r.geo_precision in ("street", "approximate"))
             for r in rows]
    return MarkerPage(items=items, total=total, truncated=total > len(items))


@router.get("/batch", response_model=list[CardOut])
def batch(db: DB, ids: str = Query(pattern=r"^\d+(,\d+){0,199}$")):
    """Cards for saved listings of guests (removed ones included, flagged by freshness.status)."""
    wanted = [int(i) for i in ids.split(",")]
    rows = {l.id: l for l in db.scalars(select(Listing).where(Listing.id.in_(wanted)))}
    states, lab = source_states(db), labels()
    return [card(rows[i], states, lab) for i in wanted if i in rows]


@router.get("/compare", response_model=list[DetailOut])
def compare(db: DB, ids: str = Query(pattern=r"^\d+(,\d+){0,3}$")):
    wanted = [int(i) for i in ids.split(",")]
    rows = {l.id: l for l in db.scalars(select(Listing).where(Listing.id.in_(wanted)))}
    states, lab = source_states(db), labels()
    return [detail(rows[i], states, lab) for i in wanted if i in rows]


def _get(db, listing_id: int) -> Listing:
    l = db.get(Listing, listing_id)
    if l is None:
        raise HTTPException(404, "Объявление не найдено")
    return l


@router.get("/{listing_id}", response_model=DetailOut)
def get_listing(listing_id: int, db: DB):
    return detail(_get(db, listing_id), source_states(db), labels())


@router.get("/{listing_id}/similar", response_model=list[CardOut])
def similar(listing_id: int, db: DB):
    states, lab = source_states(db), labels()
    return [card(l, states, lab) for l in S.similar(db, _get(db, listing_id))]


@router.get("/{listing_id}/surroundings")
async def surroundings(listing_id: int, db: DB):
    return await surroundings_payload(db, _get(db, listing_id))
