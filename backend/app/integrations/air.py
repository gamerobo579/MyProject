"""Air quality inputs.

  measured  — sensor.community outdoor PM sensors (24 h means, ODbL), stored in `air_sensors`
  modeled   — Open-Meteo / Copernicus CAMS model, ~11 km resolution (NOT a measurement), cached per 0.1° cell
"""
from __future__ import annotations

import statistics
from datetime import datetime, timedelta, timezone

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.integrations.base import SourceError
from app.models import AirSensor, AreaCache
from app.models.listing import aware, utcnow
from app.services.geo import haversine

KZ_BBOX = (40.5, 46.4, 55.5, 87.4)  # south, west, north, east


def _f(v) -> float | None:
    try:
        x = float(v)
        return x if 0 <= x <= 1000 else None   # drop sensor glitches
    except (TypeError, ValueError):
        return None


async def refresh_sensors(db: Session) -> int:
    """Download the global 24 h mean file once, keep outdoor sensors in Kazakhstan that report PM."""
    s = get_settings()
    try:
        async with httpx.AsyncClient(timeout=180, headers={"User-Agent": s.user_agent}) as c:
            r = await c.get(s.sensor_community_url)
            r.raise_for_status()
            rows = r.json()
    except (httpx.HTTPError, ValueError) as e:
        raise SourceError(f"sensor.community unreachable: {e}") from e
    n = 0
    now = utcnow()
    for row in rows:
        loc = row.get("location") or {}
        if loc.get("country") != "KZ" or loc.get("indoor"):
            continue
        vals = {v["value_type"]: v["value"] for v in row.get("sensordatavalues", [])}
        pm10, pm25 = _f(vals.get("P1")), _f(vals.get("P2"))
        if pm10 is None and pm25 is None:
            continue
        sid = row["sensor"]["id"]
        obj = db.get(AirSensor, sid) or AirSensor(sensor_id=sid)
        obj.lat, obj.lon = float(loc["latitude"]), float(loc["longitude"])
        obj.pm25, obj.pm10 = pm25, pm10
        obj.sensor_type = row["sensor"]["sensor_type"]["name"]
        obj.measured_at = now
        db.merge(obj)
        n += 1
    db.commit()
    return n


def sensors_near(db: Session, lat: float, lon: float, radius_m: float = 3000) -> list[dict]:
    d = radius_m / 111_000
    q = select(AirSensor).where(AirSensor.lat.between(lat - d, lat + d), AirSensor.lon.between(lon - 2 * d, lon + 2 * d))
    out = []
    for s in db.scalars(q):
        dist = haversine(lat, lon, s.lat, s.lon)
        if dist <= radius_m:
            out.append({"id": s.sensor_id, "type": s.sensor_type, "distance_m": round(dist), "pm25": s.pm25,
                        "pm10": s.pm10, "at": s.measured_at.isoformat() if s.measured_at else None})
    return sorted(out, key=lambda x: x["distance_m"])


def sensors_fresh(db: Session, max_age_h: int) -> bool:
    last = db.scalar(select(AirSensor.measured_at).order_by(AirSensor.measured_at.desc()).limit(1))
    return bool(last) and (utcnow() - aware(last)) < timedelta(hours=max_age_h)


async def model_cell(db: Session, lat: float, lon: float, ttl_h: int = 6) -> dict | None:
    """CAMS model mean of the last 24 h for the 0.1° cell containing the point (cached)."""
    key = f"om:{round(lat, 1)}:{round(lon, 1)}"
    hit = db.get(AreaCache, key)
    if hit and (utcnow() - aware(hit.fetched_at)) < timedelta(hours=ttl_h):
        return hit.data or None
    s = get_settings()
    try:
        async with httpx.AsyncClient(timeout=30, headers={"User-Agent": s.user_agent}) as c:
            r = await c.get(s.open_meteo_aq_url, params={"latitude": round(lat, 1), "longitude": round(lon, 1),
                            "hourly": "pm2_5,pm10", "past_days": 1, "forecast_days": 1, "timezone": "UTC"})
            r.raise_for_status()
            h = r.json()["hourly"]
    except (httpx.HTTPError, KeyError, ValueError):
        return hit.data if hit else None               # stale model value is better than none
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:00")
    idx = [i for i, t in enumerate(h["time"]) if t <= now][-24:]
    pm25 = [h["pm2_5"][i] for i in idx if h["pm2_5"][i] is not None]
    pm10 = [h["pm10"][i] for i in idx if h["pm10"][i] is not None]
    data = {"pm25": round(statistics.fmean(pm25), 1) if pm25 else None,
            "pm10": round(statistics.fmean(pm10), 1) if pm10 else None,
            "hours": len(idx), "until": h["time"][idx[-1]] if idx else None}
    db.merge(AreaCache(key=key, data=data, fetched_at=utcnow()))
    db.commit()
    return data
