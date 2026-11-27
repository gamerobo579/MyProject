"""CLI: python -m app.tasks.sync [source ...] [--enrich]   (no argument = every enabled source)"""
from __future__ import annotations

import asyncio
import logging
import sys

from app.database.session import init_db
from app.integrations import get_adapters
from app.services.enrich import enrich_pending
from app.services.ingest import run_source


async def main(argv: list[str]) -> None:
    init_db()
    names = [a for a in argv if not a.startswith("--")] or list(get_adapters())
    for name in names:
        print(await run_source(name))
    if "--enrich" in argv or not [a for a in argv if not a.startswith("--")]:
        print({"enriched": await enrich_pending()})


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main(sys.argv[1:]))
