"""Offline Gemini tests: synthetic catalog, fake model, no .env or network."""

from types import SimpleNamespace

import psycopg
import pytest
from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage, ToolMessage

from backend.gemini import GeminiError, _create_gemini_chat, generate_with_gemini, run_gemini
from backend.main import ProductOut, create_app, generation_provider
from backend.rag import MAX_TOOL_STEPS, CatalogToolset

ROW = {
    "id": "B000000001", "name": "Sample Tool", "description": "A hand tool",
    "category": "Tools", "price": None, "average_rating": None, "rating_number": None,
}


class FakeChat:
    """Queue realistic LangChain responses and track messages and closure."""

    def __init__(self, responses):
        self.responses = iter(responses)
        self.messages = []
        self.closed = False
        self.client = SimpleNamespace(close=self.close)

    def close(self):
        self.closed = True

    def bind_tools(self, tools):
        assert {tool.name for tool in tools} == {"search_catalog", "product_details", "catalog_statistics"}
        return self

    def invoke(self, messages):
        self.messages.append(list(messages))
        result = next(self.responses)
        if isinstance(result, Exception):
            raise result
        return result


def tool_call(name="search_catalog", args=None, count=1):
    return AIMessage(content="", tool_calls=[
        {"name": name, "args": {"query": "tool"} if args is None else args, "id": f"call-{i}"}
        for i in range(count)
    ])


@pytest.fixture
def configured(monkeypatch):
    monkeypatch.setattr("backend.main.load_dotenv", lambda *a, **k: False)
    monkeypatch.setenv("GENERATION_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "fake-key-never-send")
    monkeypatch.setenv("GEMINI_MODEL", "test-chat-model")
    monkeypatch.setenv("DATABASE_URL", "postgresql://test.invalid/catalog")
    monkeypatch.setattr("backend.main.verify_catalog", lambda dsn: None)
    monkeypatch.setattr("backend.main.catalog_stats", lambda dsn: {"product_count": 1})
    monkeypatch.setattr("backend.main.search_products", lambda *a, **k: ([ROW], 1))
    monkeypatch.setattr("backend.rag.search_products", lambda *a, **k: ([ROW], 1))
    monkeypatch.setattr("backend.rag.catalog_stats", lambda dsn: {"product_count": 1})
    return monkeypatch


@pytest.mark.parametrize("missing", ["GEMINI_API_KEY", "GEMINI_MODEL"])
@pytest.mark.parametrize("value", [None, "", "  "])
def test_required_configuration(configured, missing, value):
    if value is None:
        configured.delenv(missing)
    else:
        configured.setenv(missing, value)
    with pytest.raises(ValueError, match=missing):
        generation_provider()


def test_local_mode_needs_no_gemini_settings(configured):
    configured.setenv("GENERATION_PROVIDER", "extractive")
    configured.delenv("GEMINI_API_KEY")
    configured.delenv("GEMINI_MODEL")
    with TestClient(create_app()) as client:
        assert client.post("/api/rag/ask", json={"question": "tool"}).json()["provider"] == "local"


def test_factory_explicitly_selects_developer_api(configured):
    captured = {}
    configured.setattr("langchain_google_genai.ChatGoogleGenerativeAI", lambda **kw: captured.update(kw))
    _create_gemini_chat()
    assert captured["model"] == "test-chat-model"
    assert captured["google_api_key"] == "fake-key-never-send"
    assert captured["vertexai"] is False
    assert captured["use_interactions_api"] is False
    assert captured["max_retries"] == 0
    assert captured["timeout"] == 60
    assert captured["max_output_tokens"] == 1024


def test_installed_gemini_sdk_accepts_catalog_tools(configured):
    chat = _create_gemini_chat()
    try:
        from backend.rag import _langchain_tools

        assert chat.bind_tools(_langchain_tools(CatalogToolset("test"))) is not None
    finally:
        chat.client.close()


def test_routes_and_no_model_call_on_startup_or_no_matches(configured):
    chats = []

    def factory():
        chat = FakeChat([AIMessage(content="See [B000000001].")] if not chats else [
            tool_call(), AIMessage(content="A hand tool [B000000001]."),
        ])
        chats.append(chat)
        return chat

    configured.setattr("backend.gemini._create_gemini_chat", factory)
    with TestClient(create_app()) as client:
        assert client.get("/api/catalog").json()["mode"] == "gemini"
        assert chats == []
        assert client.post("/api/ask", json={"question": "  "}).status_code == 422
        assert client.post("/api/rag/ask", json={"question": "  "}).status_code == 422
        answer = client.post("/api/ask", json={"question": "tool"}).json()
        assert answer["mode"] == "gemini"
        assert answer["sources"][0]["id"] == ROW["id"]
        assert "[B000000001]" in chats[0].messages[0][1].content
        tools_answer = client.post("/api/rag/ask", json={"question": "tool"}).json()
        assert tools_answer["provider"] == "gemini"
        assert tools_answer["sources"] == [ROW]
        assert all(chat.closed for chat in chats)
        configured.setattr("backend.main.search_products", lambda *a, **k: ([], 0))
        assert client.post("/api/ask", json={"question": "missing"}).json()["sources"] == []
        assert len(chats) == 2


def test_parallel_tool_calls_cannot_exceed_budget(configured):
    calls = []
    configured.setattr("backend.rag.catalog_stats", lambda dsn: calls.append(True) or {"product_count": 1})
    chat = FakeChat([tool_call("catalog_statistics", {}, count=5), AIMessage(content="One product.")])
    result = run_gemini("Count products", CatalogToolset("test"), lambda: chat)
    assert len(calls) == MAX_TOOL_STEPS
    assert result.provider == "gemini"
    assert result.sources == []
    assert len([m for m in chat.messages[-1] if isinstance(m, ToolMessage)]) == 5
    assert chat.closed


@pytest.mark.parametrize("response", [AIMessage(content=""), AIMessage(content="Unsupported answer")])
def test_requires_tool_evidence(configured, response):
    chat = FakeChat([response])
    with pytest.raises(GeminiError, match="without retrieving"):
        run_gemini("tool", CatalogToolset("test"), lambda: chat)
    assert chat.closed


def test_invalid_tool_arguments_are_rejected(configured):
    chat = FakeChat([tool_call(args={"query": "tool", "top_k": 100})])
    with pytest.raises(GeminiError, match="invalid catalog tool arguments"):
        run_gemini("tool", CatalogToolset("test"), lambda: chat)
    assert chat.closed


def test_unknown_tools_never_become_evidence(configured):
    chat = FakeChat([tool_call("not_a_tool", {}) for _ in range(MAX_TOOL_STEPS)])
    with pytest.raises(GeminiError, match="did not retrieve"):
        run_gemini("tool", CatalogToolset("test"), lambda: chat)
    assert chat.closed


@pytest.mark.parametrize("responses", [[AIMessage(content="")], [tool_call(), AIMessage(content="")]])
def test_empty_answers_are_rejected(configured, responses):
    chat = FakeChat(responses)
    with pytest.raises(GeminiError, match="no answer text"):
        if len(responses) == 1:
            generate_with_gemini("tool", [ProductOut.model_validate(ROW)], lambda: chat)
        else:
            run_gemini("tool", CatalogToolset("test"), lambda: chat)
    assert chat.closed


@pytest.mark.parametrize("endpoint", ["/api/ask", "/api/rag/ask"])
def test_provider_failures_are_safe_502(configured, caplog, endpoint):
    chat = FakeChat([RuntimeError("private-key-or-request-text")])
    configured.setattr("backend.gemini._create_gemini_chat", lambda: chat)
    with TestClient(create_app()) as client:
        response = client.post(endpoint, json={"question": "tool"})
    assert response.status_code == 502
    assert "Gemini request failed" in response.json()["detail"]
    assert "private-key" not in response.text + caplog.text
    assert chat.closed


def test_database_failure_remains_503(configured):
    def fail(*a, **k):
        raise psycopg.OperationalError("private database details")

    configured.setattr("backend.rag.search_products", fail)
    chat = FakeChat([tool_call()])
    configured.setattr("backend.gemini._create_gemini_chat", lambda: chat)
    with TestClient(create_app()) as client:
        response = client.post("/api/rag/ask", json={"question": "tool"})
    assert response.status_code == 503
    assert "private" not in response.text
    assert chat.closed


def test_construction_failure_is_sanitized(configured):
    def fail():
        raise ValueError("private-key")

    with pytest.raises(GeminiError, match="configuration failed") as error:
        run_gemini("tool", CatalogToolset("test"), fail)
    assert "private-key" not in str(error.value)
