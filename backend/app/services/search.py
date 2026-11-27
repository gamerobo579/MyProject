"""Search: translate validated filters into one SQL query. All filters combine with AND; list filters with OR inside."""
from __future__ import annotations

from sqlalchemy import Select, and_, case, func, or_, select
from sqlalchemy.orm import Session

from app.models import Listing
from app.models.listing import utcnow
from app.schemas.listing import Filters

ENV_RANK = case((Listing.env_level == "high", 0), (Listing.env_level == "mid", 1), (Listing.env_level == "low", 2), else_=3)
TRAFFIC_RANK = case((Listing.traffic_level == "low", 0), (Listing.traffic_level == "mid", 1),
                    (Listing.traffic_level == "high", 2), else_=3)
FRESH = func.coalesce(Listing.published_at, Listing.first_seen_at)
SORTS = {
    "newest": [FRESH.desc(), Listing.id.desc()],
    "price_asc": [Listing.price_kzt.asc().nulls_last(), Listing.id],
    "price_desc": [Listing.price_kzt.desc().nulls_last(), Listing.id],
    "area_desc": [Listing.area_total.desc().nulls_last(), Listing.id],
    "ppm_asc": [Listing.price_per_m2.asc().nulls_last(), Listing.id],
    "env": [ENV_RANK, FRESH.desc()],
    "traffic": [TRAFFIC_RANK, FRESH.desc()],
}


def _level_clause(col, values: list[str]):
    real = [v for v in values if v != "na"]
    parts = []
    if real:
        parts.append(col.in_(real))
    if "na" in values:
        parts.append(col.is_(None))
    return or_(*parts)


def to_kzt_bounds(f: Filters, usd_rate: float | None) -> tuple[int | None, int | None]:
    """Filter bounds are typed in the chosen currency; prices are compared in KZT."""
    if f.currency == "KZT":
        return f.price_min, f.price_max
    if not usd_rate:
        raise ValueError("USD rate unavailable")
    return (round(f.price_min * usd_rate) if f.price_min is not None else None,
            round(f.price_max * usd_rate) if f.price_max is not None else None)


def where_clauses(f: Filters, usd_rate: float | None = None) -> list:
    L = Listing
    w = [L.status == "active", L.duplicate_of.is_(None)]
    pmin, pmax = to_kzt_bounds(f, usd_rate)
    rng = [(L.price_kzt, pmin, pmax), (L.price_per_m2, f.ppm_min, f.ppm_max), (L.area_total, f.area_min, f.area_max),
           (L.area_kitchen, f.kitchen_min, f.kitchen_max), (L.floor, f.floor_min, f.floor_max),
           (L.floors_total, f.floors_min, f.floors_max), (L.build_year, f.year_min, f.year_max)]
    for col, lo, hi in rng:
        if lo is not None:
            w.append(col >= lo)
        if hi is not None:
            w.append(col <= hi)
    if f.q:
        for token in f.q.lower().split():
            w.append(L.search_text.like(f"%{token}%"))
    if f.street:
        w.append(L.search_text.like(f"%{f.street.lower()}%"))
    for col, v in ((L.city, f.city), (L.district, f.district), (L.neighborhood, f.neighborhood)):
        if v:
            w.append(col == v)
    if f.tx:
        w.append(L.tx.in_(f.tx))
    if f.property_type:
        w.append(L.property_type.in_(f.property_type))
    if f.rooms:
        parts = []
        if exact := [r for r in f.rooms if r < 5]:
            parts.append(L.rooms.in_(exact))
        if any(r >= 5 for r in f.rooms):                   # "5+" means five or more
            parts.append(L.rooms >= 5)
        w.append(or_(*parts))
    if f.not_first:
        w.append(L.floor > 1)
    if f.not_last:
        w.append(and_(L.floor.is_not(None), L.floors_total.is_not(None), L.floor < L.floors_total))
    for col, vals in ((L.material, f.material), (L.condition, f.condition), (L.bathroom, f.bathroom),
                      (L.seller_type, f.seller), (L.source, f.source)):
        if vals:
            w.append(col.in_(vals))
    for col, v in ((L.balcony, f.balcony), (L.furniture, f.furniture), (L.parking, f.parking), (L.elevator, f.elevator)):
        if v:
            w.append(col.is_(True))
    if f.env:
        w.append(_level_clause(L.env_level, f.env))
    if f.traffic:
        w.append(_level_clause(L.traffic_level, f.traffic))
    if f.bbox:
        s, we, n, e = (float(x) for x in f.bbox.split(","))
        w += [L.lat.between(s, n), L.lon.between(we, e)]
    return w


def search(db: Session, f: Filters, usd_rate: float | None) -> tuple[list[Listing], int]:
    w = where_clauses(f, usd_rate)
    total = db.scalar(select(func.count()).select_from(Listing).where(*w)) or 0
    q: Select = select(Listing).where(*w).order_by(*SORTS[f.sort]).limit(f.per_page).offset((f.page - 1) * f.per_page)
    return list(db.scalars(q)), total


def markers(db: Session, f: Filters, usd_rate: float | None, limit: int = 1500) -> tuple[list[Listing], int]:
    w = where_clauses(f, usd_rate) + [Listing.lat.is_not(None), Listing.geo_precision != "none"]
    total = db.scalar(select(func.count()).select_from(Listing).where(*w)) or 0
    q = select(Listing.id, Listing.lat, Listing.lon, Listing.price, Listing.currency, Listing.rooms, Listing.area_total,
               Listing.env_level, Listing.traffic_level, Listing.geo_precision).where(*w).order_by(*SORTS[f.sort]).limit(limit)
    return list(db.execute(q)), total


def similar(db: Session, l: Listing, limit: int = 6) -> list[Listing]:
    w = [Listing.status == "active", Listing.duplicate_of.is_(None), Listing.id != l.id,
         Listing.tx == l.tx, Listing.property_type == l.property_type]
    if l.city:
        w.append(Listing.city == l.city)
    if l.rooms is not None:
        w.append(Listing.rooms == l.rooms)
    order = [func.abs(Listing.price_kzt - l.price_kzt)] if l.price_kzt else [FRESH.desc()]
    return list(db.scalars(select(Listing).where(*w).order_by(*order).limit(limit)))
