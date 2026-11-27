"""Small pure helpers that turn source-specific values into the platform's vocabulary."""
from __future__ import annotations

import re

MASK = re.compile(r"[*•×xX]{2,}|\.{3}|…")


def split_phone(raw: str | None) -> tuple[str | None, str | None]:
    """-> (full number as +7XXXXXXXXXX, masked number as published). A masked number is never completed."""
    if not raw or not raw.strip():
        return None, None
    raw = raw.strip()
    if MASK.search(raw):
        return None, raw
    digits = re.sub(r"\D", "", raw)
    if len(digits) == 11 and digits[0] in "78":
        return "+7" + digits[1:], None
    if len(digits) == 10:
        return "+7" + digits, None
    if 10 <= len(digits) <= 15:
        return "+" + digits, None
    return None, None


def to_kzt(price: int | None, currency: str, usd_rate: float | None) -> int | None:
    if price is None:
        return None
    if currency == "KZT":
        return price
    if currency == "USD" and usd_rate:
        return round(price * usd_rate)
    return None


def dedup_key(tx: str, ptype: str, lat: float | None, lon: float | None, rooms: int | None,
              area: float | None, floor: int | None) -> str | None:
    """Same flat on two sites => same key. Needs real coordinates and an area; otherwise no cross-source matching."""
    if lat is None or lon is None or not area:
        return None
    return f"{tx}|{ptype}|{lat:.4f}|{lon:.4f}|{rooms}|{round(area)}|{floor}"


def street_and_number(address: str | None) -> tuple[str | None, str | None]:
    if not address:
        return None, None
    head, _, tail = address.rpartition(",")
    if head and re.match(r"^\s*\d", tail):
        return head.strip(), tail.strip()
    return address.strip(), None
