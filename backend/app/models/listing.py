"""The single normalised listing table every source is mapped to."""
from datetime import datetime, timezone

from sqlalchemy import JSON, BigInteger, Boolean, DateTime, Float, ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database.session import Base

# Normalised vocabularies (also used by API validation and the frontend)
TX = ("sale", "rent_long", "rent_short")
PROPERTY_TYPES = ("apartment", "house", "cottage", "townhouse", "land", "commercial")
SELLER_TYPES = ("owner", "agent", "agency", "developer")
LEVELS = ("low", "mid", "high")
GEO_PRECISION = ("exact", "building", "street", "approximate", "none")


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def aware(d: datetime | None) -> datetime | None:
    """SQLite returns naive datetimes; everything we store is UTC."""
    return d.replace(tzinfo=timezone.utc) if d is not None and d.tzinfo is None else d


class Listing(Base):
    __tablename__ = "listings"
    __table_args__ = (
        UniqueConstraint("source", "source_id", name="uq_source_listing"),
        Index("ix_list_search", "status", "tx", "property_type", "city"),
        Index("ix_list_geo", "lat", "lon"),
        Index("ix_list_price", "price_kzt"),
        Index("ix_list_dedup", "dedup_key"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    # --- identity ---------------------------------------------------------
    source: Mapped[str] = mapped_column(String(32))
    source_id: Mapped[str] = mapped_column(String(64))
    source_url: Mapped[str] = mapped_column(Text)               # kept internally; never rendered as a button
    dedup_key: Mapped[str | None] = mapped_column(String(96))
    duplicate_of: Mapped[int | None] = mapped_column(ForeignKey("listings.id"))

    # --- basics -----------------------------------------------------------
    title: Mapped[str] = mapped_column(String(300))
    description: Mapped[str | None] = mapped_column(Text)
    tx: Mapped[str] = mapped_column(String(12), default="sale")
    property_type: Mapped[str] = mapped_column(String(16), default="apartment")
    price: Mapped[int | None] = mapped_column(BigInteger)       # in `currency`
    currency: Mapped[str] = mapped_column(String(3), default="KZT")
    price_kzt: Mapped[int | None] = mapped_column(BigInteger)
    price_per_m2: Mapped[int | None] = mapped_column(BigInteger)  # KZT

    # --- location ---------------------------------------------------------
    city: Mapped[str | None] = mapped_column(String(80))
    district: Mapped[str | None] = mapped_column(String(120))
    neighborhood: Mapped[str | None] = mapped_column(String(120))
    street: Mapped[str | None] = mapped_column(String(160))
    house_number: Mapped[str | None] = mapped_column(String(32))
    address: Mapped[str | None] = mapped_column(String(300))
    lat: Mapped[float | None] = mapped_column(Float)
    lon: Mapped[float | None] = mapped_column(Float)
    geo_precision: Mapped[str] = mapped_column(String(12), default="none")
    geo_source: Mapped[str | None] = mapped_column(String(32))  # source | yandex-geocoder | nominatim

    # --- characteristics ----------------------------------------------------
    rooms: Mapped[int | None] = mapped_column(Integer)
    area_total: Mapped[float | None] = mapped_column(Float)
    area_living: Mapped[float | None] = mapped_column(Float)
    area_kitchen: Mapped[float | None] = mapped_column(Float)
    area_land: Mapped[float | None] = mapped_column(Float)
    floor: Mapped[int | None] = mapped_column(Integer)
    floors_total: Mapped[int | None] = mapped_column(Integer)
    material: Mapped[str | None] = mapped_column(String(32))
    build_year: Mapped[int | None] = mapped_column(Integer)
    condition: Mapped[str | None] = mapped_column(String(48))
    bathroom: Mapped[str | None] = mapped_column(String(16))    # separate | combined | multiple
    balcony: Mapped[bool | None] = mapped_column(Boolean)
    furniture: Mapped[bool | None] = mapped_column(Boolean)
    parking: Mapped[bool | None] = mapped_column(Boolean)
    elevator: Mapped[bool | None] = mapped_column(Boolean)
    extra: Mapped[dict | None] = mapped_column(JSON)            # anything else the source exposed
    search_text: Mapped[str | None] = mapped_column(Text)       # lower-cased title/address/description for LIKE search

    # --- media + seller -----------------------------------------------------
    images: Mapped[list | None] = mapped_column(JSON)           # [{"s": small, "m": medium, "l": large}]
    main_image: Mapped[str | None] = mapped_column(Text)
    seller_name: Mapped[str | None] = mapped_column(String(160))
    seller_type: Mapped[str | None] = mapped_column(String(12))
    seller_phone: Mapped[str | None] = mapped_column(String(32))          # only a number the source/feed publishes openly
    phone_policy: Mapped[str | None] = mapped_column(String(20))          # public | hidden_by_source (click-to-reveal) | NULL
    seller_email: Mapped[str | None] = mapped_column(String(160))
    agency_name: Mapped[str | None] = mapped_column(String(160))

    # --- lifecycle ----------------------------------------------------------
    status: Mapped[str] = mapped_column(String(10), default="active")  # active | removed
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    source_updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    first_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    last_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    last_verified_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    removed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    # --- derived: surroundings / environment / traffic -------------------------
    env_level: Mapped[str | None] = mapped_column(String(8), index=True)      # low|mid|high ; NULL = no data
    env_data: Mapped[dict | None] = mapped_column(JSON)
    traffic_level: Mapped[str | None] = mapped_column(String(8), index=True)
    traffic_data: Mapped[dict | None] = mapped_column(JSON)
    infra: Mapped[dict | None] = mapped_column(JSON)            # {category: {"name":..., "distance_m":...}}
    infra_score: Mapped[int | None] = mapped_column(Integer)    # categories (of 7) within 1 km
    enriched_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
