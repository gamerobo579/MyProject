"""Copy the whole database from SQLite (development) to PostgreSQL (production).

    python scripts/sqlite_to_postgres.py sqlite:///backend/qonys.db postgresql://qonys:qonys@localhost:5432/qonys

The target must be empty or only contain tables created by this app; existing rows are replaced (merged by primary key).
Naive SQLite datetimes are UTC, so they are stamped as such before they reach timestamptz columns.
"""
import sys
from datetime import timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import DateTime, create_engine, select  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app import models  # noqa: E402,F401  (registers the tables)
from app.database.session import Base  # noqa: E402

BATCH = 500


def fix(row: dict, tz_cols: set[str]) -> dict:
    return {k: (v.replace(tzinfo=timezone.utc) if k in tz_cols and v is not None and v.tzinfo is None else v) for k, v in row.items()}


def main(src_url: str, dst_url: str) -> None:
    dst_url = dst_url.replace("postgresql://", "postgresql+psycopg://", 1) if dst_url.startswith("postgresql://") else dst_url
    src, dst = create_engine(src_url), create_engine(dst_url)
    Base.metadata.create_all(dst)
    for table in Base.metadata.sorted_tables:                       # parents before children (foreign keys)
        tz_cols = {c.name for c in table.columns if isinstance(c.type, DateTime)}
        n = 0
        with src.connect() as s, Session(dst) as d:
            for rows in iter(lambda r=s.execute(select(table)).mappings(): [dict(x) for x in r.fetchmany(BATCH)], []):
                for row in rows:
                    d.merge(_instance(table, fix(row, tz_cols)))
                n += len(rows)
                d.commit()
        print(f"{table.name}: {n} rows")


def _instance(table, row: dict):
    mapper = next(m for m in Base.registry.mappers if m.local_table is table)
    return mapper.class_(**row)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
