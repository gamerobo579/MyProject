"""FastAPI entry point:  uvicorn app.main:app --reload --port 8000"""
from __future__ import annotations

import asyncio
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api import admin, auth, favorites, listings, meta
from app.config import ROOT, get_settings
from app.database.session import init_db
from app.tasks.scheduler import scheduler

logging.basicConfig(level=logging.INFO)
DIST = ROOT / "frontend" / "dist"


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    if get_settings().secret_key == "dev-only-change-me":
        logging.getLogger("qonys").warning("SECRET_KEY is the built-in development value — set your own in .env before deploying")
    task = asyncio.create_task(scheduler()) if get_settings().sync_enabled else None
    yield
    if task:
        task.cancel()


app = FastAPI(title="Qonys API", version="0.1.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=get_settings().cors_list, allow_methods=["*"], allow_headers=["*"])

for r in (meta.router, listings.router, auth.router, favorites.router, admin.router):
    app.include_router(r, prefix="/api")

if DIST.exists():                                      # single-process deployment: API + built SPA
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str):
        if path.startswith("api/"):
            raise HTTPException(404)
        f = (DIST / path).resolve()
        return FileResponse(f if f.is_file() and DIST in f.parents else Path(DIST / "index.html"))
