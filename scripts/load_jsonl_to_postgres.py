"""Stream a bounded JSONL slice into the Module 1 PostgreSQL catalog."""

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import psycopg
from dotenv import load_dotenv

from backend.jsonl_ingest import load_jsonl_file


DEFAULT_INPUT = ROOT / "data" / "hardware-catalog" / "raw" / "meta_categories" / "meta_Tools_and_Home_Improvement.jsonl"
load_dotenv(ROOT / ".env", override=False)


def main() -> int:
    """Parse safe limits and report counts without printing catalog content."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input", type=Path,
        default=Path(os.environ.get("HARDWARE_JSONL_PATH", str(DEFAULT_INPUT))),
        help="JSONL file (default: HARDWARE_JSONL_PATH or the hardware-catalog path)",
    )
    parser.add_argument(
        "--limit", type=int, default=200,
        help="maximum physical lines to read; 0 explicitly streams to EOF (default: 200)",
    )
    parser.add_argument("--batch-size", type=int, default=50, help="upsert rows per transaction (default: 50)")
    parser.add_argument("--dsn", default=os.environ.get("DATABASE_URL"), help="PostgreSQL DSN; defaults to DATABASE_URL")
    args = parser.parse_args()
    if args.limit < 0:
        parser.error("--limit must be zero or a positive number")
    if args.batch_size < 1:
        parser.error("--batch-size must be at least one")
    if not args.dsn:
        parser.error("provide --dsn or set DATABASE_URL")
    if not args.input.is_file():
        parser.error(f"JSONL input does not exist: {args.input}")

    try:
        result = load_jsonl_file(args.input, args.dsn, args.limit, args.batch_size)
    except (OSError, psycopg.Error, ValueError) as exc:
        print(f"Import failed ({type(exc).__name__}). Check the input, PostgreSQL connection, and schema permissions.", file=sys.stderr)
        return 1
    print(f"Read {result.lines_read} lines; upserted {result.rows_upserted} products.")
    if result.skipped:
        print("Skipped lines: " + ", ".join(f"{reason}={count}" for reason, count in result.skipped.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
