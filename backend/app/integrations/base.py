"""Common contract of all listing sources.

An adapter turns one source into a stream of events:
    Upsert(NormalizedListing)   full record (new or changed)
    Touch(source_id, fields)    listing seen alive; refresh a few fields only
    Gone(source_id)             source says the listing is unpublished / deleted
Persistence, deduplication and bookkeeping live in services/ingest.py, never in adapters.
"""
from __future__ import annotations

from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from datetime import datetime

from pydantic import BaseModel, Field


class SourceError(Exception):
    """The source could not be reached / parsed. Existing records are kept and flagged as possibly outdated."""


class Image(BaseModel):
    s: str | None = None   # ~400 px (cards)
    m: str | None = None   # ~800 px
    l: str | None = None   # ~1280 px (gallery)


class NormalizedListing(BaseModel):
    source: str
    source_id: str
    source_url: str
    title: str
    description: str | None = None
    tx: str = "sale"
    property_type: str = "apartment"
    price: int | None = None
    currency: str = "KZT"
    city: str | None = None
    district: str | None = None
    neighborhood: str | None = None
    street: str | None = None
    house_number: str | None = None
    address: str | None = None
    lat: float | None = None
    lon: float | None = None
    geo_precision: str = "none"
    geo_source: str | None = None
    rooms: int | None = None
    area_total: float | None = None
    area_living: float | None = None
    area_kitchen: float | None = None
    area_land: float | None = None
    floor: int | None = None
    floors_total: int | None = None
    material: str | None = None
    build_year: int | None = None
    condition: str | None = None
    bathroom: str | None = None
    balcony: bool | None = None
    furniture: bool | None = None
    parking: bool | None = None
    elevator: bool | None = None
    extra: dict = Field(default_factory=dict)
    images: list[Image] = Field(default_factory=list)
    seller_name: str | None = None
    seller_type: str | None = None
    seller_phone: str | None = None            # raw; normalised on ingest
    phone_policy: str | None = None            # "hidden_by_source" when the site only reveals it on click
    seller_email: str | None = None
    agency_name: str | None = None
    published_at: datetime | None = None
    source_updated_at: datetime | None = None


@dataclass
class Upsert:
    item: NormalizedListing


@dataclass
class Touch:
    source_id: str
    fields: dict = field(default_factory=dict)


@dataclass
class Gone:
    source_id: str


Event = Upsert | Touch | Gone


@dataclass
class Known:
    last_verified_at: datetime
    status: str
    url: str


@dataclass
class SyncContext:
    known: dict[str, Known]                    # source_id -> state of rows we already hold
    now: datetime


class Adapter:
    name: str = ""
    label: str = ""                            # shown in the UI, e.g. "krisha.kz"
    domain: str = ""
    homepage: str = ""
    access: str = ""                           # one-line explanation of the access method (About page)

    def status(self) -> dict:
        """{'state': 'active'|'disabled'|'requires_authorization', 'detail': str}"""
        raise NotImplementedError

    async def sync(self, ctx: SyncContext) -> AsyncIterator[Event]:  # pragma: no cover - interface
        raise NotImplementedError
        yield
