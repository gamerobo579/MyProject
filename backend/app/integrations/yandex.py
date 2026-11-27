"""Yandex Maps integration (server side): HTTP Geocoder for listings that arrive without coordinates.

The JavaScript API key used by the browser is a separate, public, domain-restricted key (VITE_YANDEX_MAPS_API_KEY).
Without YANDEX_GEOCODER_KEY we fall back to OpenStreetMap Nominatim (usage policy: identified UA, ≤ 1 req/s).
Whatever service answers, the result carries `precision` and `source`; coordinates are never invented.
"""
from __future__ import annotations

import asyncio

import httpx

from app.config import get_settings

KZ_BBOX = "46.4,40.5~87.4,55.5"                      # lon,lat ~ lon,lat
_YA_PRECISION = {"exact": "exact", "number": "building", "near": "building", "range": "building",
                 "street": "street", "other": "approximate"}
_lock = asyncio.Lock()


def _nominatim_precision(rank: int) -> str:
    return "building" if rank >= 30 else "street" if rank >= 26 else "approximate"


async def geocode(address: str | None, city: str | None = None) -> dict | None:
    """-> {'lat','lon','precision','source'} or None when the service cannot place the address."""
    s = get_settings()
    query = ", ".join(x for x in (city, address) if x)
    if not address or not query:
        return None
    async with _lock, httpx.AsyncClient(timeout=20, headers={"User-Agent": s.user_agent}) as c:
        try:
            if s.yandex_geocoder_key:
                r = await c.get("https://geocode-maps.yandex.ru/1.x/", params={
                    "apikey": s.yandex_geocoder_key, "geocode": f"Казахстан, {query}", "format": "json",
                    "results": 1, "lang": "ru_RU", "bbox": KZ_BBOX, "rspn": 1})
                r.raise_for_status()
                members = r.json()["response"]["GeoObjectCollection"]["featureMember"]
                if not members:
                    return None
                g = members[0]["GeoObject"]
                lon, lat = (float(v) for v in g["Point"]["pos"].split())
                prec = g["metaDataProperty"]["GeocoderMetaData"].get("precision", "other")
                return {"lat": lat, "lon": lon, "precision": _YA_PRECISION.get(prec, "approximate"), "source": "yandex-geocoder"}
            await asyncio.sleep(1.1)
            r = await c.get(s.nominatim_url, params={"q": query, "format": "jsonv2", "limit": 1, "countrycodes": "kz"})
            r.raise_for_status()
            res = r.json()
            if not res:
                return None
            return {"lat": float(res[0]["lat"]), "lon": float(res[0]["lon"]),
                    "precision": _nominatim_precision(int(res[0].get("place_rank", 0))), "source": "nominatim"}
        except (httpx.HTTPError, KeyError, ValueError):
            return None
