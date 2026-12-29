"""Bounded JSONL-to-PostgreSQL ingestion with per-batch commits."""

from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

import psycopg

from .database import create_schema, upsert_records
from .jsonl_catalog import iter_jsonl_lines, normalize_product


@dataclass(frozen=True)
class LoadSummary:
    """Counts for a single streaming import; no catalog values are retained."""

    lines_read: int
    rows_upserted: int
    skipped: dict[str, int]


def ingest_stream(source: BinaryIO, connection, limit: int = 200,
                  batch_size: int = 50) -> LoadSummary:
    """Parse and upsert a bounded batch at a time from a binary JSONL stream."""
    if limit < 0:
        raise ValueError("limit must be zero or a positive number")
    if batch_size < 1:
        raise ValueError("batch_size must be at least one")

    create_schema(connection)
    connection.commit()
    counts: Counter[str] = Counter()
    batch = []
    rows_upserted = 0
    for item in iter_jsonl_lines(source, limit):
        counts["lines_read"] += 1
        if item.error:
            counts[item.error] += 1
            continue
        try:
            batch.append(normalize_product(item.value))
        except ValueError:
            counts["invalid_product"] += 1
            continue
        if len(batch) >= batch_size:
            rows_upserted += upsert_records(connection, batch)
            connection.commit()
            batch.clear()
    if batch:
        rows_upserted += upsert_records(connection, batch)
        connection.commit()
    return LoadSummary(
        lines_read=counts["lines_read"],
        rows_upserted=rows_upserted,
        skipped={key: counts[key] for key in sorted(counts) if key != "lines_read"},
    )


def load_jsonl_file(path: Path, dsn: str, limit: int = 200,
                    batch_size: int = 50) -> LoadSummary:
    """Stream a file into PostgreSQL without retaining more than one batch."""
    with path.open("rb") as source, psycopg.connect(dsn, connect_timeout=5) as connection:
        return ingest_stream(source, connection, limit=limit, batch_size=batch_size)
