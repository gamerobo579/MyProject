"""OpenStreetMap objects around a point through the Overpass API (ODbL).

One request covers a ~1 km grid cell; the result is cached in `area_cache`, so neighbouring listings share it.
Overpass is a shared public service: we throttle, back off and try mirrors (OVERPASS_URLS).
"""
from __future__ import annotations

import asyncio
import re

import httpx

from app.config import get_settings
from app.integrations.base import SourceError
from app.services.geo import decimate

CELL = 0.01          # grid step in degrees (~1.1 km x 0.8 km)
RADIUS = 1700        # m around the cell centre => >= 1 km around any point of the cell

POI_RULES: list[tuple[str, str, re.Pattern]] = [  # (category, osm key, value regex)
    ("school", "amenity", re.compile(r"^school$")),
    ("kindergarten", "amenity", re.compile(r"^(kindergarten|childcare)$")),
    ("hospital", "amenity", re.compile(r"^(hospital|clinic)$")),
    ("pharmacy", "amenity", re.compile(r"^pharmacy$")),
    ("grocery", "shop", re.compile(r"^(supermarket|convenience|greengrocer)$")),
    ("mall", "shop", re.compile(r"^mall$")),
    ("transit", "highway", re.compile(r"^bus_stop$")),
    ("transit", "railway", re.compile(r"^(station|tram_stop|subway_entrance)$")),
    ("transit", "amenity", re.compile(r"^bus_station$")),
    ("university", "amenity", re.compile(r"^(university|college)$")),
    ("food", "amenity", re.compile(r"^(restaurant|cafe|fast_food)$")),
    ("sports", "leisure", re.compile(r"^(sports_centre|fitness_centre|stadium|swimming_pool)$")),
]
ROAD_CLASS = {"motorway": "motorway", "motorway_link": "motorway", "trunk": "trunk", "trunk_link": "trunk",
              "primary": "primary", "primary_link": "primary", "secondary": "secondary"}

QUERY = """[out:json][timeout:60];
(
 nwr(around:{r},{lat},{lon})["amenity"~"^(school|kindergarten|childcare|hospital|clinic|pharmacy|university|college|restaurant|cafe|fast_food|bus_station)$"];
 nwr(around:{r},{lat},{lon})["shop"~"^(supermarket|convenience|greengrocer|mall)$"];
 nwr(around:{r},{lat},{lon})["highway"="bus_stop"];
 nwr(around:{r},{lat},{lon})["railway"~"^(station|tram_stop|subway_entrance)$"];
 nwr(around:{r},{lat},{lon})["leisure"~"^(sports_centre|fitness_centre|stadium|swimming_pool)$"];
);
out center tags;
way(around:{r},{lat},{lon})["leisure"~"^(park|garden)$"];
out geom tags;
way(around:{r},{lat},{lon})["highway"~"^(motorway|motorway_link|trunk|trunk_link|primary|primary_link|secondary)$"];
out geom tags;
(way(around:{r},{lat},{lon})["landuse"="industrial"];
 way(around:{r},{lat},{lon})["man_made"="works"];
 way(around:{r},{lat},{lon})["power"="plant"];
 node(around:{r},{lat},{lon})["man_made"~"^(works|chimney)$"];
 node(around:{r},{lat},{lon})["power"="plant"];);
out geom tags;
"""


def _name(tags: dict) -> str | None:
    return tags.get("name:ru") or tags.get("name") or tags.get("brand") or tags.get("operator")


def _poi_category(tags: dict) -> str | None:
    for cat, key, rx in POI_RULES:
        if key in tags and rx.match(tags[key]):
            return cat
    return None


def _geom(el: dict) -> list[list[float]]:
    return [[round(p["lat"], 5), round(p["lon"], 5)] for p in el.get("geometry", [])]


def _is_industry(t: dict) -> bool:
    return t.get("landuse") == "industrial" or t.get("man_made") in ("works", "chimney") or t.get("power") == "plant"


def parse(elements: list[dict]) -> dict:
    out: dict = {"pois": [], "parks": [], "roads": [], "industry": []}
    for el in elements:
        t = el.get("tags") or {}
        if "geometry" in el:                                   # ways returned with `out geom`
            g = _geom(el)
            if t.get("leisure") in ("park", "garden"):
                out["parks"].append({"n": _name(t), "g": decimate(g)})
            elif t.get("highway") in ROAD_CLASS:
                out["roads"].append({"c": ROAD_CLASS[t["highway"]], "n": t.get("name:ru") or t.get("name") or t.get("ref"),
                                     "g": decimate(g, 40)})
            elif _is_industry(t):
                out["industry"].append({"n": _name(t), "k": t.get("landuse") or t.get("man_made") or t.get("power"),
                                        "g": decimate(g)})
            continue
        c = el.get("center") or ({"lat": el["lat"], "lon": el["lon"]} if "lat" in el else None)
        if c is None:                                          # relation without centre
            continue
        cat = _poi_category(t)
        if cat:
            out["pois"].append({"c": cat, "n": _name(t), "lat": round(c["lat"], 6), "lon": round(c["lon"], 6)})
        elif _is_industry(t):
            out["industry"].append({"n": _name(t), "k": t.get("man_made") or t.get("power"),
                                    "g": [[round(c["lat"], 5), round(c["lon"], 5)]]})
    return out


async def fetch_area(lat: float, lon: float) -> dict:
    s = get_settings()
    urls = [u.strip() for u in s.overpass_urls.split(",") if u.strip()]
    q = QUERY.format(r=RADIUS, lat=round(lat, 5), lon=round(lon, 5))
    last = "no Overpass URL configured"
    async with httpx.AsyncClient(timeout=90, headers={"User-Agent": s.user_agent}) as c:
        for attempt in range(3):
            for url in urls:
                try:
                    r = await c.post(url, data={"data": q})
                    if r.status_code == 200 and r.headers.get("content-type", "").startswith("application/json"):
                        return parse(r.json().get("elements", []))
                    last = f"{url}: HTTP {r.status_code}"
                except (httpx.HTTPError, ValueError) as e:
                    last = f"{url}: {e}"
            await asyncio.sleep(3 * (attempt + 1))
    raise SourceError(f"Overpass unavailable ({last})")
