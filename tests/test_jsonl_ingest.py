import json
from io import BytesIO

import pytest

from backend.database import UPSERT_SQL
from backend.jsonl_catalog import iter_jsonl_lines, normalize_product
from backend.jsonl_ingest import ingest_stream


def test_jsonl_reader_limits_physical_lines_and_labels_skips():
    source = BytesIO(b'{"parent_asin":"A","title":"One"}\n\n{bad}\n[]\n\xff\n{"parent_asin":"B"}\n')
    result = list(iter_jsonl_lines(source, limit=5))
    assert [item.number for item in result] == [1, 2, 3, 4, 5]
    assert [item.error for item in result] == [None, "blank", "invalid_json", "not_object", "invalid_encoding"]


def test_normalize_product_fields_from_small_synthetic_record():
    result = normalize_product({
        "parent_asin": "B000000001",
        "title": "Cordless drill",
        "description": ["Compact drill", "For home projects"],
        "features": ["Two speeds", "Rechargeable"],
        "main_category": "Tools & Home Improvement",
        "categories": ["Tools", "Power Tools"],
        "price": "$1,299.50",
        "average_rating": 4.7,
        "rating_number": 28,
    })
    assert result.parent_asin == "B000000001"
    assert result.description == "Compact drill For home projects"
    assert "Rechargeable" in result.search_text
    assert "Tools & Home Improvement" in result.search_text
    assert result.category == "Tools & Home Improvement"
    assert str(result.price) == "1299.50"
    assert str(result.average_rating) == "4.7"
    assert result.rating_number == 28
    assert result.raw_json["title"] == "Cordless drill"


def test_optional_invalid_numbers_are_unknown_and_required_fields_are_checked():
    result = normalize_product({
        "parent_asin": "B000000001", "title": "Product",
        "price": "price unavailable", "average_rating": 7,
    })
    assert result.price is None
    assert result.average_rating is None
    with pytest.raises(ValueError, match="parent_asin"):
        normalize_product({"parent_asin": "B000000002"})
    with pytest.raises(ValueError, match="parent_asin"):
        normalize_product({"parent_asin": "x" * 101, "title": "Product"})


class FakeCursor:
    def __init__(self, connection):
        self.connection = connection

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def executemany(self, statement, rows):
        self.connection.batches.append((statement, list(rows)))


class FakeConnection:
    def __init__(self):
        self.statements = []
        self.batches = []
        self.commits = 0

    def execute(self, statement):
        self.statements.append(statement)

    def cursor(self):
        return FakeCursor(self)

    def commit(self):
        self.commits += 1


def test_ingestion_batches_upserts_and_reports_skips():
    lines = [
        {"parent_asin": f"B00000000{i}", "title": f"Tool {i}"}
        for i in range(1, 4)
    ]
    source = BytesIO(
        ("\n".join(json.dumps(line) for line in lines) + "\ninvalid\n").encode("utf-8")
    )
    connection = FakeConnection()
    result = ingest_stream(source, connection, limit=4, batch_size=2)
    assert result.lines_read == 4
    assert result.rows_upserted == 3
    assert result.skipped == {"invalid_json": 1}
    assert [len(batch[1]) for batch in connection.batches] == [2, 1]
    assert connection.commits == 3  # schema plus each independently committed batch
    assert "ON CONFLICT (parent_asin) DO UPDATE" in UPSERT_SQL


def test_repeated_ingestion_upserts_same_ids_without_growing_fake_store():
    class StoreCursor(FakeCursor):
        def executemany(self, statement, rows):
            assert "ON CONFLICT (parent_asin) DO UPDATE" in statement
            for row in rows:
                self.connection.records[row[0]] = row[1]

    class StoreConnection(FakeConnection):
        def __init__(self):
            super().__init__()
            self.records = {}

        def cursor(self):
            return StoreCursor(self)

    connection = StoreConnection()
    for title in ("Old", "Updated"):
        source = BytesIO(json.dumps({"parent_asin": "B000000001", "title": title}).encode())
        ingest_stream(source, connection, limit=1, batch_size=1)
    assert connection.records == {"B000000001": "Updated"}
