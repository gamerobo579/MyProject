"""Environment / traffic / surroundings logic and geographic maths. Inputs are synthetic geometry (no network)."""
import asyncio

import pytest

from app.database.session import SessionLocal
from app.integrations import air
from app.models import AirSensor
from app.models.listing import utcnow
from app.services import enrich
from app.services.geo import dist_to_area, dist_to_polyline, haversine, inside

LAT, LON = 43.2380, 76.9450
SQUARE = [[43.2000, 76.9000], [43.2000, 76.9100], [43.2100, 76.9100], [43.2100, 76.9000], [43.2000, 76.9000]]


def road(cls: str, dlat: float, name="Тестовая") -> dict:           # an east-west road dlat degrees north of the point (1° ≈ 111 km)
    return {"c": cls, "n": name, "g": [[LAT + dlat, LON - 0.01], [LAT + dlat, LON + 0.01]]}


# ---- geo ------------------------------------------------------------------------------------------------------------
def test_haversine_known_distances():
    assert haversine(43.2389, 76.8897, 51.1605, 71.4704) == pytest.approx(970_000, rel=0.02)        # Almaty → Astana ≈ 970 km
    assert haversine(LAT, LON, LAT, LON) == 0
    assert haversine(LAT, LON, LAT + 0.001, LON) == pytest.approx(111.2, rel=0.01)


def test_polyline_and_polygon_distance():
    line = [[LAT + 0.001, LON - 0.01], [LAT + 0.001, LON + 0.01]]
    assert dist_to_polyline(LAT, LON, line) == pytest.approx(111, rel=0.02)
    assert dist_to_polyline(LAT, LON, []) == float("inf")
    assert inside(43.205, 76.905, SQUARE) and not inside(43.3, 76.9, SQUARE)
    assert dist_to_area(43.205, 76.905, SQUARE) == 0 and dist_to_area(43.215, 76.905, SQUARE) == pytest.approx(556, rel=0.02)


# ---- traffic (road-network exposure; explicitly NOT live traffic) --------------------------------------------------
@pytest.mark.parametrize("roads,level", [
    ([road("primary", 0.0005)], "high"),            # 55 m from a main street
    ([road("trunk", 0.002)], "high"),               # 220 m from a trunk road
    ([road("primary", 0.003)], "mid"),              # 330 m
    ([road("secondary", 0.001)], "mid"),            # 110 m
    ([road("secondary", 0.004)], "low"),            # 440 m: too far to matter
    ([road("primary", 0.02)], "low"),               # 2.2 km
])
def test_traffic_levels(roads, level):
    t = enrich.traffic_assessment({"roads": roads, "pois": []}, LAT, LON)
    assert t["level"] == level and t["kind"] == "road_network" and "не онлайн-пробки" in t["note"]


def test_traffic_without_osm_data_is_unknown_not_low():
    t = enrich.traffic_assessment({"roads": [], "pois": []}, LAT, LON)
    assert t["level"] is None
    assert enrich.traffic_assessment(None, LAT, LON)["level"] is None


# ---- environment -----------------------------------------------------------------------------------------------------
def add_sensor(db, sid, pm25, pm10=None, dlat=0.002):
    db.add(AirSensor(sensor_id=sid, lat=LAT + dlat, lon=LON, pm25=pm25, pm10=pm10, sensor_type="TEST", measured_at=utcnow()))
    db.commit()


def assess(area=None, model=None):
    async def run():
        orig = air.model_cell
        async def fake_model(db, lat, lon, ttl=6):
            return model
        air.model_cell = fake_model
        try:
            with SessionLocal() as db:
                return await enrich.environment_assessment(db, area, LAT, LON)
        finally:
            air.model_cell = orig
    return asyncio.run(run())


@pytest.mark.parametrize("pm25,pm10,level", [(8, 20, "high"), (15, 45, "high"), (16, 20, "mid"), (35, 60, "mid"), (36, 20, "low"), (10, 120, "low")])
def test_measured_thresholds_use_the_worst_pollutant(db_clean, pm25, pm10, level):
    with SessionLocal() as db:
        add_sensor(db, 1, pm25, pm10)
    e = assess()
    assert e["level"] == level and e["basis"] == "measured" and e["pm25"] == pm25
    assert {f["kind"] for f in e["factors"] if f["key"] in ("pm25", "pm10")} == {"measured"}


def test_median_of_several_sensors_resists_one_glitch(db_clean):
    with SessionLocal() as db:
        for i, v in enumerate((10, 12, 400)):
            add_sensor(db, i + 1, v, None, dlat=0.001 * (i + 1))
    assert assess()["pm25"] == 12


def test_industry_nearby_lowers_the_level_one_step(db_clean):
    with SessionLocal() as db:
        add_sensor(db, 1, 8, 20)
    near = {"industry": [{"n": "Завод", "k": "industrial", "g": [[LAT + 0.003, LON]]}], "parks": []}      # ≈ 330 m
    far = {"industry": [{"n": "Завод", "k": "industrial", "g": [[LAT + 0.05, LON]]}], "parks": []}
    assert assess(near)["level"] == "mid" and "снижен" in assess(near)["explanation"]
    assert assess(far)["level"] == "high"


def test_no_data_says_so_instead_of_inventing_a_score(db_clean):
    e = assess(area=None, model=None)
    assert e["level"] is None and e["basis"] == "none" and "Недостаточно данных" in e["explanation"]


def test_modelled_data_is_labelled_as_a_model(db_clean):
    e = assess(model={"pm25": 20.0, "pm10": 30.0})
    assert e["level"] == "mid" and e["basis"] == "modeled"
    assert {f["kind"] for f in e["factors"] if f["key"] in ("pm25", "pm10")} == {"modeled"}
    assert any("CAMS" in s["name"] for s in e["sources"])


def test_sensors_outside_the_radius_are_ignored(db_clean):
    with SessionLocal() as db:
        add_sensor(db, 1, 5, 10, dlat=0.05)                          # ≈ 5.5 km away
    assert assess()["basis"] == "none"


# ---- surroundings ------------------------------------------------------------------------------------------------------
def test_nearby_uses_real_distances_and_sorts():
    area = {"pois": [{"c": "school", "n": "Далеко", "lat": LAT + 0.01, "lon": LON}, {"c": "school", "n": "Рядом", "lat": LAT + 0.001, "lon": LON},
                     {"c": "pharmacy", "n": "Аптека", "lat": LAT, "lon": LON + 0.002}, {"c": "school", "n": "Вне радиуса", "lat": LAT + 0.1, "lon": LON}],
            "parks": [{"n": "Парк", "g": SQUARE}], "roads": [], "industry": []}
    n = enrich.nearby(area, LAT, LON)
    assert [p["name"] for p in n["school"]] == ["Рядом", "Далеко"]
    assert n["school"][0]["distance_m"] == round(haversine(LAT, LON, LAT + 0.001, LON))
    assert n["pharmacy"][0]["distance_m"] == pytest.approx(163, abs=3) and n["hospital"] == []
    summary, score = enrich.infra_summary(area, LAT, LON)
    assert "hospital" not in summary and score == 2                   # school + pharmacy within 1 km; the rest unknown
