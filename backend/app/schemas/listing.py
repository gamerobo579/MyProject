"""API response/request models. `source_url` is deliberately absent: it is kept in the DB for verification only."""
from __future__ import annotations

from datetime import datetime
from typing import Annotated, Literal

from fastapi import Query
from pydantic import BaseModel, Field, field_validator

Level = Literal["low", "mid", "high"]
Tx = Literal["sale", "rent_long", "rent_short"]
PType = Literal["apartment", "house", "cottage", "townhouse", "land", "commercial"]
SellerType = Literal["owner", "agent", "agency", "developer"]
Sort = Literal["newest", "price_asc", "price_desc", "area_desc", "ppm_asc", "env", "traffic"]


# ----------------------------------------------------------------------------- output
class SellerOut(BaseModel):
    name: str | None = None
    type: str | None = None
    phone: str | None = None                  # only a number the source/feed publishes openly
    phone_policy: str | None = None           # public | hidden_by_source | None
    email: str | None = None
    agency: str | None = None


class SourceOut(BaseModel):
    key: str
    label: str
    listing_id: str


class FreshnessOut(BaseModel):
    status: str                               # active | removed
    state: Literal["verified", "outdated", "source_unavailable", "removed"]
    stale: bool                               # state is outdated / source_unavailable
    published_at: datetime | None = None
    source_updated_at: datetime | None = None
    last_verified_at: datetime | None = None
    first_seen_at: datetime | None = None


class InfraChip(BaseModel):
    key: str
    label: str
    name: str | None = None
    distance_m: int


class CardOut(BaseModel):
    id: int
    title: str
    tx: str
    property_type: str
    price: int | None
    currency: str
    price_kzt: int | None
    price_per_m2: int | None
    city: str | None
    district: str | None
    address: str | None
    rooms: int | None
    area_total: float | None
    floor: int | None
    floors_total: int | None
    image: str | None
    seller: SellerOut
    source: SourceOut
    env_level: str | None
    traffic_level: str | None
    infra_score: int | None
    infra_chips: list[InfraChip] = []
    lat: float | None
    lon: float | None
    geo_precision: str
    freshness: FreshnessOut


class DetailOut(CardOut):
    description: str | None
    images: list[dict]
    district: str | None
    neighborhood: str | None
    street: str | None
    house_number: str | None
    area_living: float | None
    area_kitchen: float | None
    area_land: float | None
    material: str | None
    build_year: int | None
    condition: str | None
    bathroom: str | None
    balcony: bool | None
    furniture: bool | None
    parking: bool | None
    elevator: bool | None
    extra: dict | None
    env: dict | None
    traffic: dict | None
    infra: dict | None
    geo_source: str | None


class Page(BaseModel):
    items: list[CardOut]
    total: int
    page: int
    per_page: int
    pages: int


class Marker(BaseModel):
    id: int
    lat: float
    lon: float
    price: int | None
    currency: str
    rooms: int | None
    area: float | None
    env: str | None
    traffic: str | None
    approx: bool


class MarkerPage(BaseModel):
    items: list[Marker]
    total: int
    truncated: bool


# ----------------------------------------------------------------------------- input
class Filters(BaseModel):
    q: str | None = Field(None, max_length=100)
    tx: list[Tx] = []
    property_type: list[PType] = Field([], alias="type")
    price_min: int | None = Field(None, ge=0)
    price_max: int | None = Field(None, ge=0)
    currency: Literal["KZT", "USD"] = "KZT"
    ppm_min: int | None = Field(None, ge=0)
    ppm_max: int | None = Field(None, ge=0)
    city: str | None = Field(None, max_length=80)
    district: str | None = Field(None, max_length=120)
    neighborhood: str | None = Field(None, max_length=120)
    street: str | None = Field(None, max_length=120)
    bbox: str | None = None                   # south,west,north,east
    rooms: list[Annotated[int, Field(ge=0, le=10)]] = []
    area_min: float | None = Field(None, ge=0)
    area_max: float | None = Field(None, ge=0)
    kitchen_min: float | None = Field(None, ge=0)
    kitchen_max: float | None = Field(None, ge=0)
    floor_min: int | None = None
    floor_max: int | None = None
    not_first: bool = False
    not_last: bool = False
    floors_min: int | None = None
    floors_max: int | None = None
    year_min: int | None = Field(None, ge=1800, le=2100)
    year_max: int | None = Field(None, ge=1800, le=2100)
    material: list[str] = []
    condition: list[str] = []
    bathroom: list[str] = []
    balcony: bool | None = None
    furniture: bool | None = None
    parking: bool | None = None
    elevator: bool | None = None
    seller: list[SellerType] = []
    env: list[Literal["low", "mid", "high", "na"]] = []
    traffic: list[Literal["low", "mid", "high", "na"]] = []
    source: list[str] = []
    sort: Sort = "newest"
    page: int = Field(1, ge=1, le=1000)
    per_page: int = Field(24, ge=1, le=60)

    model_config = {"populate_by_name": True, "extra": "forbid"}

    @field_validator("bbox")
    @classmethod
    def _bbox(cls, v: str | None) -> str | None:
        if v is None:
            return v
        try:
            s, w, n, e = (float(x) for x in v.split(","))
        except ValueError as exc:
            raise ValueError("bbox must be 'south,west,north,east'") from exc
        if not (-90 <= s < n <= 90 and -180 <= w < e <= 180):
            raise ValueError("bbox out of range")
        return v


FilterQuery = Annotated[Filters, Query()]
