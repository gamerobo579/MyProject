"""Korter.kz — public listing pages read as an identified, robots.txt-compliant crawler.

What we use: the application state embedded in the public HTML (window.INITIAL_STATE) of the
city listing pages and of single-listing pages. Nothing behind a button, login, captcha or /api/.
Terms of use §5.3 permit automated programs that identify themselves in the User-Agent and follow
robots.txt; see README ("Источники") for the residual risk and why this is opt-in (KORTER_ENABLED).

Phones: Korter shows the number only after a "Показать номер" click (the raw page state does contain it). That
click-to-reveal is the source's own access control, so the number is NOT extracted; the listing is flagged
phone_policy="hidden_by_source" and the UI says so.
"""
from __future__ import annotations

import json
import re
from collections.abc import AsyncIterator
from datetime import datetime, timedelta
from urllib.parse import quote

from app.config import get_settings
from app.integrations.base import (Adapter, Gone, Image, NormalizedListing, SourceError, SyncContext, Touch,
                                   Upsert)
from app.integrations.http import PoliteClient

BASE = "https://korter.kz"
CITY_SLUGS = {  # slug used in Korter URLs -> display name
    "almaty": "Алматы", "astana": "Астана", "shymkent": "Шымкент", "karaganda": "Караганда", "aktau": "Актау",
    "atyrau": "Атырау", "aktobe": "Актобе", "kostanay": "Костанай", "pavlodar": "Павлодар",
}
CATEGORY_URL = {  # category -> URL prefix on korter.kz
    "apartment": "продажа-квартир", "house": "продажа-домов", "land": "продажа-земельных-участков",
    "commercial": "продажа-коммерческой-недвижимости",
}
TYPE_MAP = {"flat": "apartment", "apartment": "apartment", "penthouse": "apartment", "house": "house",
            "country_house": "cottage", "cottage": "cottage", "townhouse": "townhouse", "plot": "land",
            "commercial": "commercial", "office": "commercial"}
SELLER_MAP = {"owner": "owner", "agent": "agent", "realtor": "agent", "agency": "agency", "developer": "developer"}


def _url(prefix: str, city_slug: str, page: int) -> str:
    # Korter's own city slugs: "продажа-квартир-алматы"
    ru_city = {"almaty": "алматы", "astana": "астана", "shymkent": "шымкент", "karaganda": "караганда",
               "aktau": "актау", "atyrau": "атырау", "aktobe": "актобе", "kostanay": "костанай",
               "pavlodar": "павлодар"}[city_slug]
    path = quote(f"{prefix}-{ru_city}")
    return f"{BASE}/{path}" + (f"?page={page}" if page > 1 else "")


def parse_state(html: str) -> dict:
    m = re.search(r"window\.INITIAL_STATE\s*=\s*", html)
    if not m:
        raise SourceError("window.INITIAL_STATE not found (page layout changed?)")
    try:
        return json.JSONDecoder().raw_decode(html[m.end():])[0]
    except json.JSONDecodeError as e:
        raise SourceError(f"cannot parse INITIAL_STATE: {e}") from e


def _dt(v: str | None) -> datetime | None:
    try:
        return datetime.fromisoformat(v) if v else None
    except ValueError:
        return None


def _split_address(addr: str | None) -> tuple[str | None, str | None]:
    if not addr:
        return None, None
    head, _, tail = addr.rpartition(",")
    if head and re.match(r"^\s*\d", tail):
        return head.strip(), tail.strip()
    return addr.strip(), None


def _images(raw: list | None) -> list[Image]:
    out = []
    for im in raw or []:
        ms = im.get("mediaSrc") or {}
        d, mob = ms.get("default") or {}, ms.get("mobile") or {}
        s = mob.get("x1") or d.get("x1")
        m = mob.get("x2") or d.get("x1")
        lg = d.get("x1") or d.get("x2") or m
        if s or lg:
            out.append(Image(s=s, m=m, l=lg))
    return out


def _title(prop_label: str | None, area: float | None, building: str | None, land: float | None, ptype: str) -> str:
    t = prop_label or "Недвижимость"
    if ptype == "land" and land:
        t = f"{t}, участок {land:g}"
    elif area:
        t = f"{t}, {area:g} м²"
    if building:
        t = f"{t} · {building}"
    return t


def summary_to_listing(a: dict, city: str) -> NormalizedListing:
    """One entry of apartmentListingStore.apartments (list page): price, area, coordinates, floors."""
    ptype = TYPE_MAP.get(a.get("propertyType") or "") or TYPE_MAP.get(a.get("propertyCategory") or "") or "apartment"
    b = a.get("building") or {}
    pos = b.get("position") or {}
    street, house_no = _split_address(a.get("address"))
    district = a.get("subLocalityNominative")
    floors = (a.get("floorNumbers") or [None])[0]
    area = a.get("area")
    land = a.get("landArea")
    link = a["link"]
    sec = a.get("section") or "sale"
    return NormalizedListing(
        source="korter", source_id=str(a["objectId"]), source_url=BASE + link,
        title=_title(a.get("propertyTypeRoomCountLabel") or a.get("propertyTypeLabel"), area, b.get("name"), land, ptype),
        tx="sale" if sec == "sale" else "rent_long",
        property_type=ptype, price=a.get("price"), currency=a.get("currency") or "KZT",
        city=city, district=f"{district} район" if district and "район" not in district else district,
        street=street, house_number=house_no, address=f"{city}, {a['address']}" if a.get("address") else city,
        lat=pos.get("lat"), lon=pos.get("lng"), geo_precision="building" if pos.get("lat") else "none",
        geo_source="source" if pos.get("lat") else None,
        rooms=a.get("roomCount"), area_total=area, area_land=land,
        floor=int(floors) if floors not in (None, "") else None,
        floors_total=(a.get("house") or {}).get("floorCount"),
        extra={"complex": b.get("name"), "land_area_raw": land},
        images=_images([{"mediaSrc": a.get("mediaSrc")}]) if a.get("mediaSrc") else [],
        source_updated_at=_dt(a.get("actualizeTime")),
    )


def merge_detail(item: NormalizedListing, state: dict) -> NormalizedListing:
    """Enrich a list-page record with the single-listing page: description, photos, seller, dates."""
    store = next((v for v in state.values() if isinstance(v, dict) and "layout" in v and "seller" in v), None)
    if not store:
        return item
    lay, seller = store.get("layout") or {}, store.get("seller") or {}
    item.description = (lay.get("description") or "").strip() or None
    imgs = _images(lay.get("images"))
    if imgs:
        item.images = imgs
    item.area_living, item.area_kitchen = lay.get("livingArea"), lay.get("kitchenArea")
    item.build_year = lay.get("builtYear")
    item.balcony = lay.get("hasBalcony") if lay.get("hasBalcony") is not None else None
    item.extra |= {k: lay.get(k) for k in ("ceilingHeight", "bedroomCount", "bathroomCount", "hasTerrace",
                                           "commissionIncluded") if lay.get(k) is not None}
    item.published_at = _dt(lay.get("publishTime")) or _dt(lay.get("createTime"))
    item.source_updated_at = _dt(lay.get("actualizeTime")) or item.source_updated_at
    fl = (lay.get("floorsByHouse") or [{}])[0]
    if fl.get("floorNumbers"):
        item.floor = int(fl["floorNumbers"][0])
    item.floors_total = fl.get("floorCount") or item.floors_total
    item.seller_name = (seller.get("name") or "").strip() or None
    item.seller_type = SELLER_MAP.get(seller.get("sellerType") or "")
    # The page state carries the seller's number although the site only shows it after "Показать номер".
    # That click-to-reveal is the source's access control, so we deliberately do not read or store it.
    item.seller_phone = None
    item.phone_policy = "hidden_by_source" if seller.get("phones") else None
    ag = seller.get("agency")
    item.agency_name = ag.get("name") if isinstance(ag, dict) else (ag or None)
    dev = (store.get("building") or {}).get("developers") or []
    if dev and not item.agency_name and isinstance(dev[0], dict):
        item.agency_name = dev[0].get("name")
        item.seller_type = item.seller_type or "developer"
    return item


def is_live(state: dict) -> bool:
    store = next((v for v in state.values() if isinstance(v, dict) and "layout" in v), None)
    lay = (store or {}).get("layout") or {}
    return bool(lay) and lay.get("available") == "yes" and lay.get("publicationStatus") == "published" \
        and not lay.get("isHidden")


class KorterAdapter(Adapter):
    name, label, domain, homepage = "korter", "korter.kz", "korter.kz", BASE
    access = ("Публичные страницы: JSON, встроенный в HTML карточек и списков. Робот представляется в User-Agent, "
              "соблюдает robots.txt и делает паузу между запросами. Номер телефона у источника скрыт за кнопкой «Показать номер» — мы его не извлекаем.")

    def status(self) -> dict:
        s = get_settings()
        if not s.korter_enabled:
            return {"state": "disabled", "detail": "Выключен (KORTER_ENABLED=false). Включите после проверки условий использования."}
        return {"state": "active", "detail": "Идентифицированный робот, robots.txt соблюдается."}

    async def sync(self, ctx: SyncContext) -> AsyncIterator:
        s = get_settings()
        cities = [c.strip() for c in s.korter_cities.split(",") if c.strip() in CITY_SLUGS]
        cats = [c.strip() for c in s.korter_categories.split(",") if c.strip() in CATEGORY_URL]
        seen: dict[str, NormalizedListing] = {}
        async with PoliteClient(BASE, s.korter_delay_s) as http:
            # 1) discovery: list pages (newest first)
            for city in cities:
                for cat in cats:
                    for page in range(1, s.korter_max_pages + 1):
                        r = await http.get(_url(CATEGORY_URL[cat], city, page))
                        st = parse_state(r.text if r else "")
                        items = [a for a in st["apartmentListingStore"]["apartments"]
                                 if a.get("objectId") and a.get("availableStatus") == "available"]
                        for a in items:
                            seen[str(a["objectId"])] = summary_to_listing(a, CITY_SLUGS[city])
                        if len(st["apartmentListingStore"]["apartments"]) < 20:
                            break
            if not seen:
                raise SourceError("no listings discovered — layout changed or source empty")
            # 2) already known + visible on the list => cheap refresh without extra requests
            for sid, it in seen.items():
                if sid in ctx.known:
                    yield Touch(sid, {"price": it.price, "source_updated_at": it.source_updated_at,
                                      "lat": it.lat, "lon": it.lon})
            # 3) new listings => fetch the detail page
            fresh = [sid for sid in seen if sid not in ctx.known][: s.korter_max_details]
            for sid in fresh:
                it = seen[sid]
                r = await http.get(it.source_url, allow_404=True)
                if r is None:
                    continue
                st = parse_state(r.text)
                if not is_live(st):
                    continue
                yield Upsert(merge_detail(it, st))
            # 4) listings that dropped off the first pages: ask the source if they still exist
            stale_before = ctx.now - timedelta(hours=12)
            old = sorted((sid for sid, k in ctx.known.items()
                          if sid not in seen and k.status == "active" and k.last_verified_at < stale_before),
                         key=lambda sid: ctx.known[sid].last_verified_at)[: s.korter_reverify]
            for sid in old:
                r = await http.get(ctx.known[sid].url, allow_404=True)
                # 404/410, or a page whose layout is unpublished/hidden, means the listing is gone.
                if r is None or not is_live(parse_state(r.text)):
                    yield Gone(sid)
                else:
                    yield Touch(sid, {})
