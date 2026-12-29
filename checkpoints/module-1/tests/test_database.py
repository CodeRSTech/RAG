from decimal import Decimal

from backend.database import search_products, verify_catalog


class FakeResult:
    def __init__(self, row=None, rows=None):
        self.row = row
        self.rows = rows or []

    def fetchone(self):
        return self.row

    def fetchall(self):
        return self.rows


class FakeConnection:
    def __init__(self):
        self.queries = []

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execute(self, query, params):
        self.queries.append((query, params))
        if query.lstrip().startswith("SELECT count"):
            return FakeResult(row={"total": 1})
        return FakeResult(rows=[{
            "parent_asin": "B000000001",
            "title": "Drill",
            "description": "d" * 1200,
            "category": "Tools",
            "price": Decimal("12.50"),
            "average_rating": Decimal("4.5"),
            "rating_number": 10,
        }])


def test_postgres_search_uses_bound_values_and_caps_source_text(monkeypatch):
    connection = FakeConnection()
    monkeypatch.setattr("backend.database.psycopg.connect", lambda *args, **kwargs: connection)

    products, total = search_products(
        "postgresql://test/catalog", "cordless drill", "Tools", Decimal("20"), 3
    )

    assert total == 1
    assert products[0]["id"] == "B000000001"
    assert len(products[0]["description"]) == 1000
    assert len(connection.queries) == 2
    assert "cordless drill" not in connection.queries[0][0]
    assert connection.queries[0][1] == (
        "cordless drill", "cordless drill", "Tools", "Tools", Decimal("20"), Decimal("20"),
    )
    assert "%s::text IS NULL" in connection.queries[0][0]
    assert "%s::numeric IS NULL" in connection.queries[0][0]


def test_startup_verification_checks_required_columns_without_creating_schema(monkeypatch):
    class Connection:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def execute(self, query):
            assert "FROM catalog_products LIMIT 0" in query
            assert "search_text" in query
            assert "raw_json" in query
            assert "CREATE" not in query

    monkeypatch.setattr("backend.database.psycopg.connect", lambda *args, **kwargs: Connection())
    verify_catalog("postgresql://test.invalid/catalog")
