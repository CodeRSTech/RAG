import pytest
from fastapi.testclient import TestClient

import backend
from backend.catalog import DEMO_PATH, load_catalog, read_catalog
from backend.main import create_app, generate_with_azure
from backend.search import ProductSearch


@pytest.fixture
def catalog():
    return read_catalog(DEMO_PATH, {name: name for name in (
        "id", "name", "description", "category", "price", "on_sale"
    )}, "Demo catalog")


def test_checkpoint_uses_its_own_backend_and_catalog():
    from pathlib import Path

    checkpoint = Path(__file__).resolve().parents[1]
    assert Path(backend.__file__).resolve().parent == checkpoint / "backend"
    assert DEMO_PATH.resolve() == checkpoint / "backend" / "demo_products.csv"


@pytest.fixture
def client(monkeypatch, catalog):
    monkeypatch.setattr("backend.main.load_dotenv", lambda *args, **kwargs: False)
    monkeypatch.setenv("GENERATION_PROVIDER", "extractive")
    with TestClient(create_app(catalog)) as client:
        yield client


def test_search_returns_relevant_product_and_no_unrelated_match(catalog):
    search = ProductSearch(catalog)
    assert search.retrieve("desk organizer")[0].id == "desk-organizer"
    assert search.retrieve("unicorns") == []


def test_ask_has_sources_and_explicit_extractive_label(client):
    response = client.post("/api/ask", json={"question": "desk organizer"})
    assert response.status_code == 200
    body = response.json()
    assert body["mode"] == "extractive"
    assert body["sources"][0]["id"] == "desk-organizer"
    assert "[desk-organizer]" in body["answer"]
    assert "not an LLM-generated answer" in body["answer"]
    assert client.post("/api/ask", json={"question": "unicorns"}).json()["sources"] == []
    assert client.post("/api/ask", json={"question": "  "}).status_code == 422


def test_demo_entry_point_ignores_provider_and_catalog_configuration(monkeypatch):
    from backend.demo import app

    def reject_dotenv(*args, **kwargs):
        raise AssertionError("The no-key demo must not load a .env file")

    monkeypatch.setattr("backend.main.load_dotenv", reject_dotenv)
    monkeypatch.setenv("GENERATION_PROVIDER", "azure")
    monkeypatch.setenv("CATALOG_CSV", "missing-custom-catalog.csv")
    with TestClient(app) as client:
        info = client.get("/api/catalog").json()
        assert info["label"] == "Demo catalog"
        assert info["count"] == 6
        assert info["mode"] == "extractive"
        result = client.post("/api/ask", json={"question": "desk organizer"}).json()
        assert result["mode"] == "extractive"
        assert result["sources"][0]["id"] == "desk-organizer"


def test_product_filters_are_deterministic(client):
    response = client.get("/api/products", params={"on_sale": "true", "max_price": "25"})
    assert response.status_code == 200
    assert {p["id"] for p in response.json()["products"]} == {"desk-organizer", "travel-mug"}
    assert response.json()["total"] == 2
    assert client.get("/api/products", params={"category": "office"}).json()["total"] == 3
    assert client.get("/api/products", params={"max_price": "-1"}).status_code == 422
    assert client.get("/api/products", params={"max_price": "NaN"}).status_code == 422


def test_custom_csv_requires_mapping_and_valid_rows(tmp_path, monkeypatch):
    path = tmp_path / "products.csv"
    path.write_text("title,detail,discount\nPen,Blue ink,yes\n", encoding="utf-8")
    monkeypatch.setenv("CATALOG_CSV", str(path))
    for field in ("ID", "NAME", "DESCRIPTION", "CATEGORY", "PRICE", "ON_SALE"):
        monkeypatch.delenv(f"CATALOG_COLUMN_{field}", raising=False)
    with pytest.raises(ValueError, match="CSV mapping requires"):
        load_catalog()
    monkeypatch.setenv("CATALOG_COLUMN_NAME", "title")
    monkeypatch.setenv("CATALOG_COLUMN_DESCRIPTION", "detail")
    monkeypatch.setenv("CATALOG_COLUMN_ON_SALE", "discount")
    result = load_catalog()
    assert result.products[0].on_sale is True
    path.write_text("title,detail,discount\nPen,Blue ink,maybe\n", encoding="utf-8")
    with pytest.raises(ValueError, match="invalid sale flag"):
        load_catalog()


def test_unmapped_field_reports_error(tmp_path, monkeypatch):
    path = tmp_path / "products.csv"
    path.write_text("title,detail\nPen,Blue ink\n", encoding="utf-8")
    catalog = read_catalog(path, {"name": "title", "description": "detail"}, "Custom CSV")
    monkeypatch.setattr("backend.main.load_dotenv", lambda *args, **kwargs: False)
    monkeypatch.setenv("GENERATION_PROVIDER", "extractive")
    with TestClient(create_app(catalog)) as client:
        response = client.get("/api/products", params={"on_sale": "true"})
        assert response.status_code == 400
        assert "no mapped on_sale" in response.json()["detail"]


def test_azure_configuration_is_explicit(monkeypatch, catalog):
    monkeypatch.setattr("backend.main.load_dotenv", lambda *args, **kwargs: False)
    monkeypatch.setenv("GENERATION_PROVIDER", "azure")
    for key in ("AZURE_OPENAI_ENDPOINT", "AZURE_OPENAI_API_KEY", "AZURE_OPENAI_DEPLOYMENT", "AZURE_OPENAI_API_VERSION"):
        monkeypatch.delenv(key, raising=False)
    with pytest.raises(ValueError, match="AZURE_OPENAI_ENDPOINT"):
        with TestClient(create_app(catalog)):
            pass


def test_azure_dispatch_uses_retrieved_sources(monkeypatch, catalog):
    monkeypatch.setattr("backend.main.load_dotenv", lambda *args, **kwargs: False)
    monkeypatch.setenv("GENERATION_PROVIDER", "azure")
    for key in ("AZURE_OPENAI_API_KEY", "AZURE_OPENAI_DEPLOYMENT", "AZURE_OPENAI_API_VERSION"):
        monkeypatch.setenv(key, "test-placeholder")
    monkeypatch.setenv("AZURE_OPENAI_ENDPOINT", "https://example.openai.azure.com/")
    monkeypatch.setattr("backend.main.generate_with_azure", lambda question, products: f"Found [{products[0].id}]")
    with TestClient(create_app(catalog)) as client:
        result = client.post("/api/ask", json={"question": "desk organizer"}).json()
        assert result["mode"] == "azure"
        assert result["answer"] == "Found [desk-organizer]"
        assert result["sources"][0]["id"] == "desk-organizer"


def test_azure_sends_question_and_retrieved_context(monkeypatch, catalog):
    from types import SimpleNamespace

    calls = {}

    class FakeClient:
        def __init__(self, **kwargs):
            self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

        def create(self, **kwargs):
            calls.update(kwargs)
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="See [desk-organizer]."))])

        def close(self):
            calls["closed"] = True

    monkeypatch.setattr("backend.main.AzureOpenAI", FakeClient)
    for key in ("AZURE_OPENAI_ENDPOINT", "AZURE_OPENAI_API_KEY", "AZURE_OPENAI_DEPLOYMENT", "AZURE_OPENAI_API_VERSION"):
        monkeypatch.setenv(key, "placeholder")
    result = generate_with_azure("desk organizer", [catalog.products[0]])
    assert result == "See [desk-organizer]."
    assert "desk organizer" in calls["messages"][1]["content"]
    assert "[desk-organizer]" in calls["messages"][1]["content"]
    assert calls["closed"] is True


def test_azure_rejects_insecure_endpoint(monkeypatch, catalog):
    monkeypatch.setattr("backend.main.load_dotenv", lambda *args, **kwargs: False)
    monkeypatch.setenv("GENERATION_PROVIDER", "azure")
    for key in ("AZURE_OPENAI_API_KEY", "AZURE_OPENAI_DEPLOYMENT", "AZURE_OPENAI_API_VERSION"):
        monkeypatch.setenv(key, "placeholder")
    monkeypatch.setenv("AZURE_OPENAI_ENDPOINT", "http://example.test")
    with pytest.raises(ValueError, match="HTTPS"):
        with TestClient(create_app(catalog)):
            pass
