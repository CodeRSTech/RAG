"""Small parameterized PostgreSQL access layer for the normalized catalog."""

from decimal import Decimal

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from .jsonl_catalog import CatalogRecord


CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS catalog_products (
    parent_asin TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    search_text TEXT NOT NULL,
    category TEXT,
    price NUMERIC,
    average_rating NUMERIC,
    rating_number BIGINT,
    raw_json JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
)
"""
CREATE_INDEX_SQL = (
    "CREATE INDEX IF NOT EXISTS catalog_products_category_idx ON catalog_products (category)",
    "CREATE INDEX IF NOT EXISTS catalog_products_price_idx ON catalog_products (price)",
    "CREATE INDEX IF NOT EXISTS catalog_products_rating_idx ON catalog_products (average_rating)",
    """CREATE INDEX IF NOT EXISTS catalog_products_search_idx
       ON catalog_products USING GIN (to_tsvector('english', search_text))""",
)
UPSERT_SQL = """
INSERT INTO catalog_products (
    parent_asin, title, description, search_text, category, price,
    average_rating, rating_number, raw_json
) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
ON CONFLICT (parent_asin) DO UPDATE SET
    title = EXCLUDED.title,
    description = EXCLUDED.description,
    search_text = EXCLUDED.search_text,
    category = EXCLUDED.category,
    price = EXCLUDED.price,
    average_rating = EXCLUDED.average_rating,
    rating_number = EXCLUDED.rating_number,
    raw_json = EXCLUDED.raw_json,
    updated_at = now()
"""
PRODUCT_COLUMNS = """
parent_asin, left(title, 200) AS title,
left(description, 1000) AS description, left(category, 200) AS category,
price, average_rating, rating_number
"""
MAX_SOURCE_TEXT_CHARS = 1000


def create_schema(connection) -> None:
    """Create the table and search/filter indexes if they do not exist."""
    connection.execute(CREATE_TABLE_SQL)
    for statement in CREATE_INDEX_SQL:
        connection.execute(statement)


def verify_catalog(dsn: str) -> None:
    """Verify connectivity and the columns used by catalog queries.

    The loader owns schema creation; startup must not modify an existing
    database. An empty table is valid.
    """
    with psycopg.connect(dsn, connect_timeout=5) as connection:
        connection.execute(
            """SELECT parent_asin, title, description, search_text, category,
                      price, average_rating, rating_number, raw_json
               FROM catalog_products LIMIT 0"""
        )


def upsert_records(connection, records: list[CatalogRecord]) -> int:
    """Insert or replace a batch by stable parent ASIN; return its row count."""
    if records:
        with connection.cursor() as cursor:
            cursor.executemany(
                UPSERT_SQL,
                (
                    (
                        record.parent_asin, record.title, record.description, record.search_text,
                        record.category, record.price, record.average_rating, record.rating_number,
                        Jsonb(record.raw_json),
                    )
                    for record in records
                ),
            )
    return len(records)


def _product_dict(row: dict) -> dict:
    """Translate a database row into the public source shape."""
    return {
        "id": row["parent_asin"],
        "name": row["title"][:200],
        "description": row["description"][:MAX_SOURCE_TEXT_CHARS],
        "category": row["category"][:200] if row["category"] else None,
        "price": row["price"],
        "average_rating": row["average_rating"],
        "rating_number": row["rating_number"],
    }


def search_products(dsn: str, query: str = "", category: str | None = None,
                    max_price: Decimal | None = None, limit: int = 10) -> tuple[list[dict], int]:
    """Search PostgreSQL text and filters with a bounded result count."""
    where = """
        (%s = '' OR to_tsvector('english', search_text) @@ plainto_tsquery('english', %s))
        AND (%s::text IS NULL OR lower(category) = lower(%s))
        AND (%s::numeric IS NULL OR price <= %s)
    """
    params = (query, query, category, category, max_price, max_price)
    with psycopg.connect(dsn, connect_timeout=5, row_factory=dict_row) as connection:
        total_row = connection.execute(
            f"SELECT count(*) AS total FROM catalog_products WHERE {where}", params
        ).fetchone()
        rows = connection.execute(
            f"""SELECT {PRODUCT_COLUMNS}
                FROM catalog_products
                WHERE {where}
                ORDER BY CASE WHEN %s = '' THEN 0
                    ELSE ts_rank(to_tsvector('english', search_text),
                                 plainto_tsquery('english', %s)) END DESC,
                    title ASC
                LIMIT %s""",
            (*params, query, query, limit),
        ).fetchall()
    return [_product_dict(row) for row in rows], total_row["total"]


def get_product(dsn: str, parent_asin: str) -> dict | None:
    """Look up one product by its stable source identifier."""
    with psycopg.connect(dsn, connect_timeout=5, row_factory=dict_row) as connection:
        row = connection.execute(
            f"SELECT {PRODUCT_COLUMNS} FROM catalog_products WHERE parent_asin = %s",
            (parent_asin,),
        ).fetchone()
    return _product_dict(row) if row else None


def catalog_stats(dsn: str) -> dict:
    """Return bounded aggregate facts, including at most ten categories."""
    with psycopg.connect(dsn, connect_timeout=5, row_factory=dict_row) as connection:
        totals = connection.execute(
            """SELECT count(*) AS product_count, avg(average_rating) AS average_rating
               FROM catalog_products"""
        ).fetchone()
        categories = connection.execute(
            """SELECT left(category, 200) AS category, count(*) AS product_count
               FROM catalog_products
               WHERE category IS NOT NULL
               GROUP BY category
               ORDER BY product_count DESC, category ASC
               LIMIT 10"""
        ).fetchall()
    return {
        "product_count": totals["product_count"],
        "average_rating": totals["average_rating"],
        "top_categories": categories,
    }
