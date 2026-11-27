"""Background synchronisation loop (runs inside the API process; use `python -m app.tasks.sync` for cron/CLI)."""
from __future__ import annotations

import asyncio
import logging

from app.config import get_settings
from app.integrations import get_adapters
from app.services.enrich import enrich_pending
from app.services.ingest import run_source_blocking

log = logging.getLogger("qonys.sync")


async def sync_all() -> list[dict]:
    results = []
    for name, adapter in get_adapters().items():
        if adapter.status()["state"] != "active":
            continue
        res = await asyncio.to_thread(run_source_blocking, name)
        log.info("sync %s: %s", name, res)
        results.append(res)
    try:
        n = await asyncio.to_thread(lambda: asyncio.run(enrich_pending()))
        log.info("enriched %s listings", n)
    except Exception:                                  # enrichment must never kill the loop
        log.exception("enrichment failed")
    return results


async def scheduler() -> None:
    await asyncio.sleep(5)                             # let the API come up first
    while True:
        try:
            await sync_all()
        except Exception:
            log.exception("sync cycle failed")
        await asyncio.sleep(get_settings().sync_interval_min * 60)
