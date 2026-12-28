from types import SimpleNamespace

import psycopg
import pytest
from fastapi.testclient import TestClient

from backend.main import ProductOut, create_app, generate_with_azure
from backend.rag import RAGResult


ROW = {
    "id": "B000000001", "name": "Sample Tool", "description": "A hand tool",
    "category": "Tools", "price": "12.50", "average_rating": "4.5", "rating_number": 12,
}
STATS = {"product_count": 1, "average_rating": "4.5", "top_categories": []}


@pytest.fixture
def configured(monkeypatch):
    monkeypatch.setattr("backend.main.load_dotenv", lambda *args, **kwargs: False)
    monkeypatch.setenv("GENERATION_PROVIDER", "extractive")
    monkeypatch.setenv("DATABASE_URL", "postgresql://test.invalid/catalog")
    monkeypatch.setattr("backend.main.verify_catalog", lambda dsn: None)
    monkeypatch.setattr("backend.main.catalog_stats", lambda dsn: STATS)
    monkeypatch.setattr("backend.rag.catalog_stats", lambda dsn: STATS)

    def search(dsn, query="", category=None, max_price=None, limit=10):
        assert dsn == "postgresql://test.invalid/catalog"
        if query == "unicorns":
            return [], 0
        return [ROW], 1

    monkeypatch.setattr("backend.main.search_products", search)
    monkeypatch.setattr("backend.rag.search_products", search)
    return monkeypatch


@pytest.fixture
def client(configured):
    with TestClient(create_app()) as client:
        yield client


def test_missing_database_fails_startup(monkeypatch):
    monkeypatch.setattr("backend.main.load_dotenv", lambda *args, **kwargs: False)
    monkeypatch.setenv("GENERATION_PROVIDER", "extractive")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with pytest.raises(RuntimeError, match="DATABASE_URL is required"):
        with TestClient(create_app()):
            pass


def test_unavailable_database_fails_without_exposing_error(configured):
    def fail(dsn):
        raise psycopg.OperationalError("sensitive connection details")

    configured.setattr("backend.main.verify_catalog", fail)
    with pytest.raises(RuntimeError, match="not initialized") as error:
        with TestClient(create_app()):
            pass
    assert "sensitive" not in str(error.value)


def test_catalog_status_and_empty_catalog(client, configured):
    assert client.get("/api/catalog").json()["count"] == 1
    configured.setattr("backend.main.catalog_stats", lambda dsn: {**STATS, "product_count": 0})
    result = client.get("/api/catalog").json()
    assert result["count"] == 0
    assert result["label"] == "PostgreSQL catalog"


def test_ask_has_postgres_sources_and_extractive_label(client):
    body = client.post("/api/ask", json={"question": "hand tool"}).json()
    assert body["mode"] == "extractive"
    assert body["sources"][0]["id"] == ROW["id"]
    assert "[B000000001]" in body["answer"]
    assert "not an LLM-generated answer" in body["answer"]
    assert client.post("/api/ask", json={"question": "unicorns"}).json()["sources"] == []
    assert client.post("/api/ask", json={"question": "  "}).status_code == 422


@pytest.mark.parametrize("endpoint", ["/api/products", "/api/db/products"])
@pytest.mark.parametrize("value", ["true", "false", ""])
def test_legacy_sale_filter_is_rejected(client, endpoint, value):
    response = client.get(endpoint, params={"on_sale": value})
    assert response.status_code == 400
    assert "not supported" in response.json()["detail"]


def test_filters_and_database_routes(client):
    assert client.get("/api/products", params={"category": "Tools", "max_price": 25}).json()["total"] == 1
    assert client.get("/api/products", params={"category": " "}).status_code == 422
    assert client.get("/api/products", params={"max_price": "-1"}).status_code == 422
    assert client.get("/api/products", params={"max_price": "NaN"}).status_code == 422
    assert client.get("/api/db/products", params={"query": "hand tool"}).json()["products"][0]["id"] == ROW["id"]
    assert client.get("/api/db/stats").json()["product_count"] == 1


def test_database_failure_after_startup_is_503(client, configured):
    def fail(*args, **kwargs):
        raise psycopg.OperationalError("private connection details")

    configured.setattr("backend.main.search_products", fail)
    response = client.post("/api/ask", json={"question": "tool"})
    assert response.status_code == 503
    assert "private" not in response.text


def test_rag_local_uses_same_postgres_catalog(client):
    body = client.post("/api/rag/ask", json={"question": "hand tool"}).json()
    assert body["provider"] == "local"
    assert body["sources"][0]["id"] == ROW["id"]
    assert "[B000000001]" in body["answer"]


def azure_settings(monkeypatch):
    monkeypatch.setenv("GENERATION_PROVIDER", "azure")
    for key in ("AZURE_OPENAI_API_KEY", "AZURE_OPENAI_DEPLOYMENT", "AZURE_OPENAI_API_VERSION"):
        monkeypatch.setenv(key, "test-placeholder")
    monkeypatch.setenv("AZURE_OPENAI_ENDPOINT", "https://example.openai.azure.com/")


def test_azure_configuration_is_explicit(configured):
    configured.setenv("GENERATION_PROVIDER", "azure")
    for key in ("AZURE_OPENAI_ENDPOINT", "AZURE_OPENAI_API_KEY", "AZURE_OPENAI_DEPLOYMENT", "AZURE_OPENAI_API_VERSION"):
        configured.delenv(key, raising=False)
    with pytest.raises(ValueError, match="AZURE_OPENAI_ENDPOINT"):
        with TestClient(create_app()):
            pass


def test_azure_dispatch_uses_retrieved_sources(configured):
    azure_settings(configured)
    configured.setattr("backend.main.generate_with_azure", lambda question, products: f"Found [{products[0].id}]")
    configured.setattr("backend.main.run_azure", lambda question, tools: RAGResult("Found [B000000001].", "azure", [ROW]))
    with TestClient(create_app()) as client:
        assert client.post("/api/ask", json={"question": "tool"}).json()["answer"] == "Found [B000000001]"
        assert client.post("/api/rag/ask", json={"question": "tool"}).json()["provider"] == "azure"


def test_azure_sends_question_and_retrieved_context(configured):
    calls = {}

    class FakeClient:
        def __init__(self, **kwargs):
            self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

        def create(self, **kwargs):
            calls.update(kwargs)
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="See [B000000001]."))])

        def close(self):
            calls["closed"] = True

    configured.setattr("backend.main.AzureOpenAI", FakeClient)
    azure_settings(configured)
    result = generate_with_azure("hand tool", [ProductOut.model_validate(ROW)])
    assert result == "See [B000000001]."
    assert "hand tool" in calls["messages"][1]["content"]
    assert "[B000000001]" in calls["messages"][1]["content"]
    assert calls["closed"] is True


def test_azure_rejects_insecure_endpoint(configured):
    azure_settings(configured)
    configured.setenv("AZURE_OPENAI_ENDPOINT", "http://example.test")
    with pytest.raises(ValueError, match="HTTPS"):
        with TestClient(create_app()):
            pass
