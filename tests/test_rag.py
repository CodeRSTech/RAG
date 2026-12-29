from types import SimpleNamespace

import pytest

from backend.rag import MAX_TOP_K, MAX_TOOL_STEPS, CatalogToolset, run_azure, run_local


ROW = {
    "id": "B000000001", "name": "Sample Tool", "description": "A hand tool",
    "category": "Tools", "price": None, "average_rating": None, "rating_number": None,
}


@pytest.fixture
def toolset(monkeypatch):
    monkeypatch.setattr("backend.rag.search_products", lambda *args: ([ROW], 1))
    monkeypatch.setattr("backend.rag.get_product", lambda dsn, product_id: ROW if product_id == ROW["id"] else None)
    monkeypatch.setattr("backend.rag.catalog_stats", lambda dsn: {
        "product_count": 6, "average_rating": None, "top_categories": [],
    })
    return CatalogToolset("postgresql://test.invalid/catalog")


def test_local_tool_fallback_returns_catalog_evidence(toolset):
    result = run_local("hand tool", toolset)
    assert result.provider == "local"
    assert result.sources[0]["id"] == ROW["id"]
    assert f"[{ROW['id']}]" in result.answer


def test_local_detail_uses_database(toolset):
    assert run_local("Find B000000001", toolset).sources == [ROW]


def test_local_stats_fallback_uses_aggregate_without_product_sources(toolset):
    result = run_local("How many products are in the catalog?", toolset)
    assert "6 products" in result.answer
    assert result.sources == []


def test_local_fallback_does_not_report_total_for_filtered_count_question(toolset):
    result = run_local("How many products are on sale?", toolset)
    assert "cannot reliably count a filtered" in result.answer
    assert result.sources == []


def test_local_fallback_does_not_report_unfiltered_rating_for_scoped_question(toolset):
    result = run_local("What is the average rating for cordless drills?", toolset)
    assert "not statistics for a filtered" in result.answer
    assert result.sources == []


def test_tool_search_rejects_unbounded_top_k(toolset):
    with pytest.raises(ValueError, match="top_k"):
        toolset.search("tool", top_k=MAX_TOP_K + 1)


def test_local_search_accepts_full_question_limit(toolset):
    assert run_local("x" * 500, toolset).sources == [ROW]


def test_azure_tool_runner_executes_at_most_three_calls_then_answers(toolset):
    stats_calls = []
    original_stats = toolset.stats

    def count_stats():
        stats_calls.append(True)
        return original_stats()

    toolset.stats = count_stats

    class BoundChat:
        def invoke(self, messages):
            calls = [{"name": "catalog_statistics", "args": {}, "id": f"call-{i}"} for i in range(5)]
            return SimpleNamespace(tool_calls=calls, content="")

    class FakeChat:
        def bind_tools(self, tools):
            assert {tool.name for tool in tools} == {"search_catalog", "product_details", "catalog_statistics"}
            return BoundChat()

        def invoke(self, messages):
            return SimpleNamespace(content="The catalog contains six products.", tool_calls=[])

    result = run_azure("How many products?", toolset, model_factory=FakeChat)
    assert len(stats_calls) == MAX_TOOL_STEPS
    assert result.provider == "azure"


def test_azure_tool_runner_rejects_answer_without_tool_evidence(toolset):
    class FakeChat:
        def bind_tools(self, tools):
            return self

        def invoke(self, messages):
            return SimpleNamespace(tool_calls=[], content="Unsupported answer.")

    with pytest.raises(ValueError, match="without retrieving"):
        run_azure("A catalog question", toolset, model_factory=FakeChat)
