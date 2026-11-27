from __future__ import annotations

import time

from fastapi import APIRouter
from sqlalchemy import func, select

from app.api.deps import DB
from app.config import get_settings
from app.integrations import get_adapters
from app.integrations.nbk import usd_kzt
from app.models import Listing, SourceState
from app.models.listing import aware
from app.services.enrich import METHODOLOGY

router = APIRouter(tags=["meta"])
_cache: dict[str, tuple[float, dict]] = {}


def _cached(key: str, ttl: int, build):
    hit = _cache.get(key)
    if hit and time.monotonic() - hit[0] < ttl:
        return hit[1]
    value = build()
    _cache[key] = (time.monotonic(), value)
    return value


@router.get("/health")
def health(db: DB):
    db.execute(select(1))
    return {"status": "ok"}


@router.get("/meta")
def meta(db: DB):
    """Source status for the About page and the data bar; never hides a failing source."""
    def build():
        counts = dict(db.execute(select(Listing.source, func.count()).where(
            Listing.status == "active", Listing.duplicate_of.is_(None)).group_by(Listing.source)).all())
        states = {s.source: s for s in db.scalars(select(SourceState))}
        sources = []
        for key, a in get_adapters().items():
            st, s = a.status(), states.get(key)
            sources.append({
                "key": key, "label": a.label, "domain": a.domain, "access": a.access, "state": st["state"],
                "detail": st["detail"], "active_listings": counts.get(key, 0),
                "last_attempt_at": aware(s.last_attempt_at) if s else None,
                "last_success_at": aware(s.last_success_at) if s else None,
                "last_error": s.last_error if s else None, "last_stats": s.last_stats if s else None})
        last = max((x["last_success_at"] for x in sources if x["last_success_at"]), default=None)
        return {"sources": sources, "total_active": sum(counts.values()), "last_success_at": last,
                "usd_kzt": usd_kzt(db), "methodology": METHODOLOGY, "stale_after_hours": get_settings().stale_after_hours,
                "sync_interval_min": get_settings().sync_interval_min if get_settings().sync_enabled else None}
    return _cached("meta", 30, build)


@router.get("/facets")
def facets(db: DB):
    """Values for the filter panel and the home page (cities with counts, price range, ...)."""
    def build():
        base = (Listing.status == "active", Listing.duplicate_of.is_(None))
        cities = db.execute(select(Listing.city, func.count()).where(*base, Listing.city.is_not(None))
                            .group_by(Listing.city).order_by(func.count().desc())).all()
        districts = db.execute(select(Listing.city, Listing.district, func.count()).where(*base, Listing.district.is_not(None))
                               .group_by(Listing.city, Listing.district).order_by(func.count().desc())).all()
        types = db.execute(select(Listing.property_type, func.count()).where(*base).group_by(Listing.property_type)).all()
        txs = db.execute(select(Listing.tx, func.count()).where(*base).group_by(Listing.tx)).all()
        lo, hi = db.execute(select(func.min(Listing.price_kzt), func.max(Listing.price_kzt)).where(*base)).one()
        env = {(k or "na"): n for k, n in db.execute(select(Listing.env_level, func.count()).where(*base).group_by(Listing.env_level))}
        traffic = {(k or "na"): n for k, n in db.execute(select(Listing.traffic_level, func.count()).where(*base).group_by(Listing.traffic_level))}
        vocab = {name: [v for (v,) in db.execute(select(col).where(*base, col.is_not(None)).distinct()).all()]
                 for name, col in (("material", Listing.material), ("condition", Listing.condition))}
        return {"cities": [{"name": c, "count": n} for c, n in cities],
                "districts": [{"city": c, "name": d, "count": n} for c, d, n in districts],
                "types": {t: n for t, n in types}, "tx": {t: n for t, n in txs},
                "price_kzt": {"min": lo, "max": hi}, "env": env, "traffic": traffic, **vocab}
    return _cached("facets", 60, build)
