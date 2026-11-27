"""Authorised feeds. Sources that do not allow scraping (krisha.kz, olx.kz) can only be connected through a feed
or API that the source owner explicitly granted to us. Two feed formats are understood:

  * YRL — the Yandex.Realty XML format used across the CIS (<realty-feed><offer internal-id=..>)
  * JSON — a list of objects whose keys equal NormalizedListing fields

A feed is a complete snapshot: offers that disappear from it are marked as removed.
"""
from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from collections.abc import AsyncIterator
from datetime import datetime, timezone

import httpx

from app.config import get_settings
from app.integrations.base import Adapter, Gone, Image, NormalizedListing, SourceError, SyncContext, Upsert

YRL_TX = {"продажа": "sale", "sale": "sale", "аренда": "rent_long", "rent": "rent_long"}
YRL_CATEGORY = {"квартира": "apartment", "flat": "apartment", "комната": "apartment", "дом": "house", "house": "house",
                "дача": "cottage", "cottage": "cottage", "коттедж": "cottage", "таунхаус": "townhouse",
                "townhouse": "townhouse", "участок": "land", "lot": "land", "коммерческая": "commercial",
                "commercial": "commercial"}
MATERIAL = {"кирпич": "brick", "панел": "panel", "монолит": "monolith", "дерев": "wood", "блок": "block"}
SELLER = {"owner": "owner", "собственник": "owner", "agent": "agent", "агент": "agent", "agency": "agency",
          "агентство": "agency", "developer": "developer", "застройщик": "developer"}


def _t(el: ET.Element, path: str) -> str | None:
    n = el.find(path)
    return n.text.strip() if n is not None and n.text and n.text.strip() else None


def _num(v: str | None) -> float | None:
    if not v:
        return None
    try:
        return float(v.replace(",", ".").replace(" ", ""))
    except ValueError:
        return None


YES, NO = {"1", "true", "да", "yes", "+"}, {"0", "false", "нет", "no", "-"}


def _flag(el: ET.Element, path: str) -> bool | None:
    v = (_t(el, path) or "").lower()
    return True if v in YES else False if v in NO else None


def _dt(v: str | None) -> datetime | None:
    try:
        d = datetime.fromisoformat(v) if v else None
        return d.replace(tzinfo=d.tzinfo or timezone.utc) if d else None
    except ValueError:
        return None


def parse_yrl(xml_text: str, source: str) -> list[NormalizedListing]:
    root = ET.fromstring(xml_text)
    for el in root.iter():                      # drop XML namespaces
        el.tag = el.tag.rsplit("}", 1)[-1]
    out = []
    for o in root.iter("offer"):
        sid = o.get("internal-id") or _t(o, "id")
        if not sid:
            continue
        cat = (_t(o, "category") or "").lower()
        ptype = YRL_CATEGORY.get(cat, "apartment")
        tx = YRL_TX.get((_t(o, "type") or "продажа").lower(), "sale")
        period = (_t(o, "price/period") or "").lower()
        if tx == "rent_long" and period in ("день", "day", "сутки"):
            tx = "rent_short"
        area = _num(_t(o, "area/value"))
        rooms = _num(_t(o, "rooms"))
        addr = _t(o, "location/address")
        bt = (_t(o, "building-type") or "").lower()
        seller_cat = (_t(o, "sales-agent/category") or "").lower()
        bath = (_t(o, "bathroom-unit") or "").lower()
        lat, lon = _num(_t(o, "location/latitude")), _num(_t(o, "location/longitude"))
        title = _t(o, "title") or f"{cat.capitalize() or 'Объект'}{f', {area:g} м²' if area else ''}"
        out.append(NormalizedListing(
            source=source, source_id=sid, source_url=_t(o, "url") or "", title=title,
            description=_t(o, "description"), tx=tx, property_type=ptype,
            price=int(_num(_t(o, "price/value")) or 0) or None, currency=(_t(o, "price/currency") or "KZT").upper()[:3],
            city=_t(o, "location/locality-name"), district=_t(o, "location/sub-locality-name") or _t(o, "location/district"),
            street=addr, address=", ".join(x for x in (_t(o, "location/locality-name"), addr) if x),
            lat=lat, lon=lon, geo_precision="exact" if lat and lon else "none", geo_source="source" if lat else None,
            rooms=int(rooms) if rooms is not None else None, area_total=area,
            area_living=_num(_t(o, "living-space/value")), area_kitchen=_num(_t(o, "kitchen-space/value")),
            area_land=_num(_t(o, "lot-area/value")),
            floor=int(_num(_t(o, "floor")) or 0) or None, floors_total=int(_num(_t(o, "floors-total")) or 0) or None,
            material=next((v for k, v in MATERIAL.items() if k in bt), None),
            build_year=int(_num(_t(o, "built-year")) or 0) or None, condition=_t(o, "renovation"),
            bathroom="separate" if "раздел" in bath else "combined" if "совмещ" in bath else None,
            balcony=_flag(o, "balcony"), parking=_flag(o, "parking"), elevator=_flag(o, "lift"),
            furniture=_flag(o, "room-furniture"),
            images=[Image(s=i.text.strip(), m=i.text.strip(), l=i.text.strip()) for i in o.findall("image") if i.text],
            seller_name=_t(o, "sales-agent/name"), seller_phone=_t(o, "sales-agent/phone"),
            seller_email=_t(o, "sales-agent/email"), agency_name=_t(o, "sales-agent/organization"),
            seller_type=next((v for k, v in SELLER.items() if k in seller_cat), None),
            published_at=_dt(_t(o, "creation-date")), source_updated_at=_dt(_t(o, "last-update-date")),
        ))
    return out


def parse_json(text: str, source: str) -> list[NormalizedListing]:
    data = json.loads(text)
    rows = data.get("listings", data) if isinstance(data, dict) else data
    return [NormalizedListing(**{**r, "source": source}) for r in rows]


class FeedAdapter(Adapter):
    def __init__(self, name: str, label: str, url: str, access: str, why: str):
        self.name, self.label, self.domain, self.homepage = name, label, label, f"https://{label}"
        self._url, self.access, self._why = url, access, why

    def status(self) -> dict:
        if self._url:
            return {"state": "active", "detail": "Авторизованный фид подключён."}
        return {"state": "requires_authorization", "detail": self._why}

    async def sync(self, ctx: SyncContext) -> AsyncIterator:
        try:
            async with httpx.AsyncClient(timeout=60, follow_redirects=True,
                                         headers={"User-Agent": get_settings().user_agent}) as c:
                r = await c.get(self._url)
                r.raise_for_status()
        except httpx.HTTPError as e:
            raise SourceError(f"feed unreachable: {e}") from e
        try:
            body = r.text.lstrip()
            items = parse_json(body, self.name) if body[:1] in "[{" and not body.startswith("<") else parse_yrl(body, self.name)
        except (ET.ParseError, ValueError, TypeError) as e:
            raise SourceError(f"feed cannot be parsed: {e}") from e
        if not items:
            raise SourceError("feed is empty — refusing to mark every listing as removed")
        ids = set()
        for it in items:
            ids.add(it.source_id)
            yield Upsert(it)
        for sid, k in ctx.known.items():           # full snapshot => anything missing is gone
            if sid not in ids and k.status == "active":
                yield Gone(sid)


def extra_feeds() -> list[FeedAdapter]:
    out = []
    for pair in get_settings().extra_feeds.split(","):
        if "=" in pair:
            name, url = (p.strip() for p in pair.split("=", 1))
            if re.fullmatch(r"[a-z0-9_-]{2,24}", name) and url:
                out.append(FeedAdapter(name, f"{name}", url, "Авторизованный фид партнёра (YRL XML или JSON).",
                                       "Фид не настроен."))
    return out
