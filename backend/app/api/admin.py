"""Operator endpoints, enabled only when ADMIN_TOKEN is set (header X-Admin-Token)."""
from __future__ import annotations

import asyncio

from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import admin
from app.integrations import get_adapters
from app.services.enrich import enrich_pending
from app.services.ingest import run_source_blocking

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(admin)])


@router.post("/sync/{source}")
async def sync_source(source: str):
    if source not in get_adapters():
        raise HTTPException(404, "Неизвестный источник")
    return await asyncio.to_thread(run_source_blocking, source)


@router.post("/enrich")
async def enrich(limit: int = 100):
    return {"enriched": await asyncio.to_thread(lambda: asyncio.run(enrich_pending(limit)))}
