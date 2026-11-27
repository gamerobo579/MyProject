"""Official USD/KZT rate of the National Bank of Kazakhstan (cached 12 h)."""
from __future__ import annotations

import xml.etree.ElementTree as ET
from datetime import datetime, timedelta

import httpx
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import AreaCache
from app.models.listing import aware, utcnow

URL = "https://nationalbank.kz/rss/get_rates.cfm"


def _fresh(row: AreaCache | None, hours: int) -> bool:
    return bool(row) and utcnow() - aware(row.fetched_at) < timedelta(hours=hours)


def usd_kzt(db: Session) -> dict | None:
    """{'rate': float, 'date': 'DD.MM.YYYY', 'source': 'nationalbank.kz'} or None if never obtained."""
    row = db.get(AreaCache, "fx:USD")
    if _fresh(row, 12):
        return row.data  # type: ignore[union-attr]
    try:
        r = httpx.get(URL, params={"fdate": datetime.now().strftime("%d.%m.%Y")}, timeout=15,
                      headers={"User-Agent": get_settings().user_agent})
        r.raise_for_status()
        root = ET.fromstring(r.text)
        for item in root.iter("item"):
            if item.findtext("title") == "USD":
                data = {"rate": float(item.findtext("description") or 0) / float(item.findtext("quant") or 1),
                        "date": root.findtext("date"), "source": "nationalbank.kz"}
                db.merge(AreaCache(key="fx:USD", data=data, fetched_at=utcnow()))
                db.commit()
                return data
    except (httpx.HTTPError, ET.ParseError, TypeError, ValueError):
        pass
    if row:
        return row.data
    fb = get_settings().usd_kzt_fallback
    return {"rate": fb, "date": None, "source": "configured fallback"} if fb else None
