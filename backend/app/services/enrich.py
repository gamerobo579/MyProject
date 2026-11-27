"""Surroundings, traffic exposure and environmental assessment of a coordinate.

Everything is computed from cached OSM objects (integrations/osm.py), sensor.community measurements and the
CAMS model (integrations/air.py). Thresholds live here so the "About" page can quote the very numbers used.
"""
from __future__ import annotations

import asyncio
import statistics
from datetime import timedelta

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database.session import session_scope
from app.integrations import air, osm
from app.integrations.base import SourceError
from app.models import AreaCache, Listing
from app.models.listing import aware, utcnow
from app.services.geo import cell, cell_center, dist_to_area, dist_to_polyline, haversine

AREA_TTL = timedelta(days=14)
WALK_M = 1000                                   # "within walking distance"
SENSOR_RADIUS_M = 3000

CATEGORIES = {  # key -> UI label (order = display order)
    "school": "Школы", "kindergarten": "Детские сады", "hospital": "Больницы и клиники", "pharmacy": "Аптеки",
    "grocery": "Продуктовые магазины", "mall": "Торговые центры", "transit": "Остановки транспорта",
    "park": "Парки", "university": "Университеты", "food": "Кафе и рестораны", "sports": "Спорт",
}
INFRA_CORE = ("school", "kindergarten", "grocery", "pharmacy", "hospital", "transit", "park")  # infra_score = x of 7
LEVEL_TEXT = {"low": "низкий", "mid": "средний", "high": "высокий"}

# PM thresholds, µg/m³, 24 h mean. Orientation: WHO 2021 guideline (PM2.5 15, PM10 45) and US EPA (PM2.5 35).
PM25_HIGH, PM25_MID = 15.0, 35.0               # <=15 high cleanliness, <=35 mid, else low
PM10_HIGH, PM10_MID = 45.0, 100.0
INDUSTRY_PENALTY_M = 1000                       # industrial object closer than this lowers the level by one step
ROAD_RULES = [  # (classes, max distance m, resulting exposure)
    (("motorway", "trunk"), 250, "high"), (("primary",), 120, "high"),
    (("primary",), 400, "mid"), (("secondary",), 150, "mid"), (("motorway", "trunk"), 600, "mid"),
]
METHODOLOGY = {
    "pm25_thresholds": {"high_max": PM25_HIGH, "mid_max": PM25_MID},
    "pm10_thresholds": {"high_max": PM10_HIGH, "mid_max": PM10_MID},
    "industry_penalty_m": INDUSTRY_PENALTY_M, "sensor_radius_m": SENSOR_RADIUS_M, "walk_m": WALK_M,
    "traffic_rules": [{"classes": list(c), "within_m": d, "level": lv} for c, d, lv in ROAD_RULES],
}


# ------------------------------------------------------------------ OSM area cache
async def get_area(db: Session, lat: float, lon: float, fetch: bool = True) -> dict | None:
    ix, iy = cell(lat, lon, osm.CELL)
    key = f"osm:{ix}:{iy}"
    row = db.get(AreaCache, key)
    if row and utcnow() - aware(row.fetched_at) < AREA_TTL:
        return row.data
    if not fetch:
        return row.data if row else None
    clat, clon = cell_center(ix, iy, osm.CELL)
    try:
        data = await osm.fetch_area(clat, clon)
    except SourceError:
        return row.data if row else None             # stale OSM data beats none
    db.merge(AreaCache(key=key, data=data, fetched_at=utcnow()))
    db.commit()
    await asyncio.sleep(1.0)                          # be gentle with the shared Overpass service
    return data


# ------------------------------------------------------------------ surroundings
def nearby(area: dict, lat: float, lon: float, radius: int = 1500, per_cat: int = 12) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {k: [] for k in CATEGORIES}
    for p in area.get("pois", []):
        d = haversine(lat, lon, p["lat"], p["lon"])
        if d <= radius and p["c"] in out:
            out[p["c"]].append({"name": p["n"], "lat": p["lat"], "lon": p["lon"], "distance_m": round(d)})
    for pk in area.get("parks", []):
        d = dist_to_area(lat, lon, pk["g"])
        if d <= radius and pk["g"]:
            # marker at the vertex of the park outline closest to the property
            v = min(pk["g"], key=lambda q: haversine(lat, lon, q[0], q[1]))
            out["park"].append({"name": pk["n"], "lat": v[0], "lon": v[1], "distance_m": round(d)})
    return {k: sorted(v, key=lambda x: x["distance_m"])[:per_cat] for k, v in out.items()}


def infra_summary(area: dict, lat: float, lon: float) -> tuple[dict, int]:
    near = nearby(area, lat, lon, radius=3000, per_cat=1)
    summary = {k: {"name": v[0]["name"], "distance_m": v[0]["distance_m"]} for k, v in near.items() if v}
    score = sum(1 for k in INFRA_CORE if k in summary and summary[k]["distance_m"] <= WALK_M)
    return summary, score


def major_roads(area: dict, lat: float, lon: float, limit: int = 5) -> list[dict]:
    best: dict[tuple, dict] = {}
    for r in area.get("roads", []):
        d = dist_to_polyline(lat, lon, r["g"])
        k = (r["n"] or r["c"], r["c"])
        if k not in best or d < best[k]["distance_m"]:
            best[k] = {"name": r["n"], "class": r["c"], "distance_m": round(d)}
    return sorted(best.values(), key=lambda x: x["distance_m"])[:limit]


def traffic_assessment(area: dict | None, lat: float, lon: float) -> dict:
    now = utcnow().isoformat()
    note = ("Оценка по классу ближайших дорог (OpenStreetMap). Это структурная оценка, а не онлайн-пробки: "
            "реальная загруженность меняется в течение дня.")
    if not area or not (area.get("roads") or area.get("pois")):
        return {"level": None, "kind": "road_network", "roads": [], "updated_at": now, "note": "Недостаточно данных OSM об этом районе."}
    roads = major_roads(area, lat, lon)
    level = "low"
    for classes, within, lv in ROAD_RULES:
        if any(r["class"] in classes and r["distance_m"] <= within for r in roads):
            level = lv
            break
    return {"level": level, "kind": "road_network", "roads": roads, "updated_at": now, "note": note,
            "source": {"name": "OpenStreetMap", "license": "ODbL"}}


# ------------------------------------------------------------------ environment
def _grade(value: float | None, high: float, mid: float) -> str | None:
    if value is None:
        return None
    return "high" if value <= high else "mid" if value <= mid else "low"


def _worst(*levels: str | None) -> str | None:
    order = ["low", "mid", "high"]
    present = [lv for lv in levels if lv]
    return min(present, key=order.index) if present else None


def _down(level: str) -> str:
    return {"high": "mid", "mid": "low", "low": "low"}[level]


def _km(m: float) -> str:
    return f"{m / 1000:.1f}".replace(".", ",") + " км" if m >= 1000 else f"{round(m)} м"


async def environment_assessment(db: Session, area: dict | None, lat: float, lon: float) -> dict:
    now = utcnow().isoformat()
    sensors = air.sensors_near(db, lat, lon, SENSOR_RADIUS_M)
    factors: list[dict] = []
    sources: list[dict] = []
    pm25 = pm10 = None
    basis, near_txt = "none", ""
    if sensors:
        vals25 = [s["pm25"] for s in sensors if s["pm25"] is not None]
        vals10 = [s["pm10"] for s in sensors if s["pm10"] is not None]
        pm25 = round(statistics.median(vals25), 1) if vals25 else None
        pm10 = round(statistics.median(vals10), 1) if vals10 else None
        basis = "measured"
        near_txt = f"{len(sensors)} датчик(ов) в радиусе {_km(SENSOR_RADIUS_M)}, ближайший — {_km(sensors[0]['distance_m'])}"
        sources.append({"name": "sensor.community (датчики жителей)", "url": "https://sensor.community", "license": "ODbL"})
    else:
        model = await air.model_cell(db, lat, lon, get_settings().env_ttl_hours)
        if model and (model["pm25"] is not None or model["pm10"] is not None):
            pm25, pm10, basis = model["pm25"], model["pm10"], "modeled"
            near_txt = "модель Copernicus CAMS, ячейка ≈ 11 км (не измерение на месте)"
            sources.append({"name": "Open-Meteo Air Quality / Copernicus CAMS (модель)", "url": "https://open-meteo.com", "license": "CC BY 4.0"})
    if pm25 is not None:
        factors.append({"key": "pm25", "label": "PM2.5, среднее за 24 ч", "value": pm25, "unit": "мкг/м³", "kind": basis,
                        "note": near_txt})
    if pm10 is not None:
        factors.append({"key": "pm10", "label": "PM10, среднее за 24 ч", "value": pm10, "unit": "мкг/м³", "kind": basis,
                        "note": near_txt})
    level = _worst(_grade(pm25, PM25_HIGH, PM25_MID), _grade(pm10, PM10_HIGH, PM10_MID))

    industry_m = None
    if area is not None:
        industry_m = min((dist_to_area(lat, lon, o["g"]) if len(o["g"]) > 3 else dist_to_polyline(lat, lon, o["g"])
                          for o in area.get("industry", [])), default=None)
        sources.append({"name": "OpenStreetMap (объекты и зелень)", "url": "https://www.openstreetmap.org", "license": "ODbL"})
        if industry_m is not None and industry_m <= 2000:
            factors.append({"key": "industry", "label": "Промышленный объект рядом", "value": round(industry_m), "unit": "м",
                            "kind": "osm", "note": "по данным OSM; влияет на оценку, если ближе "
                            f"{INDUSTRY_PENALTY_M} м"})
        else:
            factors.append({"key": "industry", "label": "Промышленные объекты в радиусе 2 км", "value": "нет", "unit": "",
                            "kind": "osm", "note": "по данным OSM (карта может быть неполной)"})
        parks = [dist_to_area(lat, lon, p["g"]) for p in area.get("parks", []) if p["g"]]
        if parks:
            factors.append({"key": "green", "label": "Ближайший парк/сквер", "value": round(min(parks)), "unit": "м",
                            "kind": "osm", "note": "справочно, на уровень не влияет"})
        if level and industry_m is not None and industry_m <= INDUSTRY_PENALTY_M:
            level = _down(level)
    if level is None:
        return {"level": None, "basis": "none", "factors": factors, "sources": sources, "updated_at": now,
                "explanation": "Недостаточно данных: рядом нет датчиков качества воздуха, а модельные данные недоступны."}
    expl = {"measured": "Оценка основана на измерениях датчиков PM2.5/PM10 рядом с объектом",
            "modeled": "Измерений рядом нет — оценка основана на модельных данных CAMS (грубое разрешение)"}[basis]
    if industry_m is not None and industry_m <= INDUSTRY_PENALTY_M:
        expl += f"; уровень снижен из-за промышленного объекта в {_km(industry_m)}"
    return {"level": level, "basis": basis, "pm25": pm25, "pm10": pm10, "factors": factors, "sources": sources,
            "updated_at": now, "explanation": expl + "."}


# ------------------------------------------------------------------ orchestration
async def enrich_listing(db: Session, l: Listing, fetch: bool = True) -> None:
    if l.lat is None or l.lon is None or l.geo_precision == "none":
        return
    area = await get_area(db, l.lat, l.lon, fetch)
    if area:
        l.infra, l.infra_score = infra_summary(area, l.lat, l.lon)
    tr = traffic_assessment(area, l.lat, l.lon)
    l.traffic_data, l.traffic_level = tr, tr["level"]
    env = await environment_assessment(db, area, l.lat, l.lon)
    l.env_data, l.env_level = env, env["level"]
    l.enriched_at = utcnow() if area else None         # no OSM data yet => try again next cycle


async def enrich_pending(limit: int | None = None) -> int:
    """After every sync: listings never enriched, or whose environment data is older than ENV_TTL_HOURS."""
    s = get_settings()
    limit = limit or s.enrich_per_run
    with session_scope() as db:
        if not air.sensors_fresh(db, s.env_ttl_hours):
            try:
                await air.refresh_sensors(db)
            except SourceError:
                pass                                   # keep old sensor values; assessments carry their own timestamps
        cutoff = utcnow() - timedelta(hours=s.env_ttl_hours)
        rows = db.scalars(select(Listing).where(
            Listing.status == "active", Listing.lat.is_not(None),
            or_(Listing.enriched_at.is_(None), Listing.enriched_at < cutoff))
            .order_by(Listing.enriched_at.is_(None).desc(), Listing.enriched_at).limit(limit)).all()
        sem = asyncio.Semaphore(2)                     # Overpass allows ~2 concurrent slots per client

        async def prefetch(lat: float, lon: float) -> None:
            async with sem:
                await get_area(db, lat, lon, True)

        cells = {cell(l.lat, l.lon, osm.CELL): (l.lat, l.lon) for l in rows if l.lat is not None and l.lon is not None}
        await asyncio.gather(*(prefetch(*c) for c in cells.values()))
        for i, l in enumerate(rows, 1):
            await enrich_listing(db, l, fetch=False)
            if i % 20 == 0:
                db.commit()
        db.commit()
        return len(rows)


async def surroundings_payload(db: Session, l: Listing) -> dict:
    """Full detail for the "Окружение" section (computed from the cached cell, fetched on first view)."""
    if l.lat is None or l.lon is None or l.geo_precision == "none":
        return {"available": False, "reason": "У объявления нет координат — окружение не рассчитывается."}
    area = await get_area(db, l.lat, l.lon, True)
    if area is None:
        return {"available": False, "reason": "Сервис данных OpenStreetMap временно недоступен. Повторите позже."}
    near = nearby(area, l.lat, l.lon)
    return {
        "available": True, "center": {"lat": l.lat, "lon": l.lon}, "precision": l.geo_precision, "radius_m": 1500,
        "approximate": l.geo_precision in ("street", "approximate"),
        "categories": [{"key": k, "label": CATEGORIES[k], "count_1km": sum(1 for i in v if i["distance_m"] <= WALK_M),
                        "items": v} for k, v in near.items()],
        "roads": major_roads(area, l.lat, l.lon, 6),
        "attribution": "Объекты: © участники OpenStreetMap (ODbL). Расстояния — по прямой.",
    }
