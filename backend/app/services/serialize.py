"""ORM row -> API model. Also decides whether a listing may be outdated."""
from __future__ import annotations

from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.integrations import get_adapters
from app.models import Listing, SourceState
from app.models.listing import aware, utcnow
from app.schemas.listing import CardOut, DetailOut, FreshnessOut, InfraChip, SellerOut, SourceOut

CHIP_LABEL = {"school": "Школа", "kindergarten": "Детсад", "hospital": "Клиника", "pharmacy": "Аптека",
              "grocery": "Магазин", "transit": "Остановка", "park": "Парк"}
CHIP_ORDER = ("school", "grocery", "transit", "pharmacy", "park", "kindergarten")


def source_states(db: Session) -> dict[str, SourceState]:
    return {s.source: s for s in db.scalars(select(SourceState))}


def labels() -> dict[str, str]:
    return {k: a.label for k, a in get_adapters().items()}


def freshness_state(l: Listing, state: SourceState | None) -> str:
    """verified | outdated | source_unavailable | removed — never presents an unchecked listing as freshly confirmed."""
    if l.status == "removed":
        return "removed"
    verified = aware(l.last_verified_at)
    # the source's latest attempt failed and did not re-verify this listing => we cannot confirm it right now
    if state and state.last_error and (state.last_attempt_at is None or verified < aware(state.last_attempt_at)):  # type: ignore[operator]
        return "source_unavailable"
    if utcnow() - verified > timedelta(hours=get_settings().stale_after_hours):  # type: ignore[operator]
        return "outdated"
    return "verified"


def _chips(l: Listing) -> list[InfraChip]:
    chips = []
    for k in CHIP_ORDER:
        v = (l.infra or {}).get(k)
        if v and v["distance_m"] <= 1000:
            chips.append(InfraChip(key=k, label=CHIP_LABEL[k], name=v["name"], distance_m=v["distance_m"]))
    return sorted(chips, key=lambda c: c.distance_m)[:3]


def _base(l: Listing, states: dict[str, SourceState], lab: dict[str, str]) -> dict:
    fs = freshness_state(l, states.get(l.source))
    return dict(
        id=l.id, title=l.title, tx=l.tx, property_type=l.property_type, price=l.price, currency=l.currency,
        price_kzt=l.price_kzt, price_per_m2=l.price_per_m2, city=l.city, district=l.district, address=l.address,
        rooms=l.rooms, area_total=l.area_total, floor=l.floor, floors_total=l.floors_total, image=l.main_image,
        seller=SellerOut(name=l.seller_name, type=l.seller_type, phone=l.seller_phone, phone_policy=l.phone_policy,
                         email=l.seller_email, agency=l.agency_name),
        source=SourceOut(key=l.source, label=lab.get(l.source, l.source), listing_id=l.source_id),
        env_level=l.env_level, traffic_level=l.traffic_level, infra_score=l.infra_score, infra_chips=_chips(l),
        lat=l.lat, lon=l.lon, geo_precision=l.geo_precision,
        freshness=FreshnessOut(status=l.status, state=fs,
                               stale=fs in ("outdated", "source_unavailable"),
                               published_at=aware(l.published_at), source_updated_at=aware(l.source_updated_at),
                               last_verified_at=aware(l.last_verified_at), first_seen_at=aware(l.first_seen_at)),
    )


def card(l: Listing, states: dict, lab: dict) -> CardOut:
    return CardOut(**_base(l, states, lab))


def detail(l: Listing, states: dict, lab: dict) -> DetailOut:
    return DetailOut(
        **_base(l, states, lab), description=l.description, images=l.images or [], neighborhood=l.neighborhood,
        street=l.street, house_number=l.house_number, area_living=l.area_living, area_kitchen=l.area_kitchen,
        area_land=l.area_land, material=l.material, build_year=l.build_year, condition=l.condition,
        bathroom=l.bathroom, balcony=l.balcony, furniture=l.furniture, parking=l.parking, elevator=l.elevator,
        extra=l.extra, env=l.env_data, traffic=l.traffic_data, infra=l.infra, geo_source=l.geo_source)
