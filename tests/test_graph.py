import pytest

from app import run_support_query, validate_query
from src.graph import build_graph, get_graph_mermaid, graph, handle_query
from src.state import SupportState


class _SpyGraph:
    """Fail immediately if validation allows a graph invocation."""

    def __init__(self) -> None:
        self.called = False

    def invoke(self, state: SupportState) -> SupportState:
        self.called = True
        raise AssertionError("Graph was invoked for invalid input.")


def test_tc01_order_query() -> None:
    assert run_support_query("Where is my order?") == (
        "We received your query: Where is my order?"
    )


def test_tc02_refund_query() -> None:
    assert run_support_query("I want a refund.") == (
        "We received your query: I want a refund."
    )


def test_tc03_general_greeting() -> None:
    assert run_support_query("Hello") == "We received your query: Hello"


def test_tc04_empty_input_rejected() -> None:
    spy_graph = _SpyGraph()

    with pytest.raises(ValueError, match="non-empty"):
        validate_query("")
    with pytest.raises(ValueError, match="non-empty"):
        run_support_query("", compiled_graph=spy_graph)  # type: ignore[arg-type]

    assert spy_graph.called is False


def test_tc05_whitespace_only_input_rejected() -> None:
    whitespace = "   \t\n  "
    spy_graph = _SpyGraph()

    with pytest.raises(ValueError, match="non-empty"):
        validate_query(whitespace)
    with pytest.raises(ValueError, match="non-empty"):
        run_support_query(whitespace, compiled_graph=spy_graph)  # type: ignore[arg-type]

    assert spy_graph.called is False


def test_tc06_node_returns_partial_update_only() -> None:
    initial_state: SupportState = {"query": "Where is my order?"}

    assert handle_query(initial_state) == {
        "response": "We received your query: Where is my order?",
    }


def test_tc07_node_does_not_mutate_input_state() -> None:
    initial_state: SupportState = {"query": "Where is my order?"}
    snapshot = dict(initial_state)

    handle_query(initial_state)

    assert initial_state == snapshot


def test_tc08_final_graph_state_preserves_query_and_response() -> None:
    compiled = build_graph()

    assert compiled.invoke({"query": "Where is my order?"}) == {
        "query": "Where is my order?",
        "response": "We received your query: Where is my order?",
    }


def test_tc09_repeated_identical_inputs_produce_identical_outputs() -> None:
    first_result = graph.invoke({"query": "Where is my order?"})
    second_result = graph.invoke({"query": "Where is my order?"})

    assert first_result == second_result


def test_tc10_consecutive_different_invocations_are_isolated() -> None:
    first_result = graph.invoke({"query": "Where is my order?"})
    second_result = graph.invoke({"query": "I want a refund."})

    assert first_result == {
        "query": "Where is my order?",
        "response": "We received your query: Where is my order?",
    }
    assert second_result == {
        "query": "I want a refund.",
        "response": "We received your query: I want a refund.",
    }
    assert first_result is not second_result


def test_compiled_graph_mermaid_visualization() -> None:
    mermaid = get_graph_mermaid()
    edges = [line.strip() for line in mermaid.splitlines() if "-->" in line]

    assert edges == ["__start__ --> handle_query;", "handle_query --> __end__;"]
