from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from typing_extensions import NotRequired




class SupportState(TypedDict):
    """Typed state schema flowing through the ResolveAI v0.1 workflow."""

    query: str
    response: NotRequired[str]


def handle_query(state: SupportState) -> dict[str, str]:
    """Generate a deterministic acknowledgement for the incoming customer query."""
    customer_query = state["query"]
    return {
        "response": f"We received your query: {customer_query}",
    }


def build_graph():
    """Construct and compile the linear ResolveAI v0.1 StateGraph."""
    builder = StateGraph(SupportState)
    builder.add_node("handle_query", handle_query)
    builder.add_edge(START, "handle_query")
    builder.add_edge("handle_query", END)
    return builder.compile()


if __name__ == "__main__":
    # AC-M01-07: Compile the graph once for reuse.
    graph = build_graph()

    # AC-M01-08 and AC-M01-09: Invoke the graph and inspect the merged state.
    first_input: SupportState = {"query": "Where is my order?"}
    first_result = graph.invoke(first_input)

    print("=== First Invocation ===")
    print("Input state: ", first_input)
    print("Final state: ", first_result)

    assert first_result == {
        "query": "Where is my order?",
        "response": "We received your query: Where is my order?",
    }, f"Unexpected final state: {first_result}"

    # AC-M01-10: Repeating the same input produces the same result.
    repeat_result = graph.invoke({"query": "Where is my order?"})
    assert repeat_result == first_result, (
        f"Non-deterministic output. First: {first_result}, repeat: {repeat_result}"
    )

    # AC-M01-11: A different input starts an independent execution.
    second_input: SupportState = {"query": "I want a refund."}
    second_result = graph.invoke(second_input)

    print("\n=== Second Invocation (Same Compiled Graph) ===")
    print("Input state: ", second_input)
    print("Final state: ", second_result)

    assert second_result == {
        "query": "I want a refund.",
        "response": "We received your query: I want a refund.",
    }, f"Unexpected second result: {second_result}"

    # AC-M01-12: Export the compiled topology as local Mermaid text.
    mermaid_output = graph.get_graph().draw_mermaid()
    print("\n=== Compiled Graph Topology (Mermaid) ===")
    print(mermaid_output)

    assert "__start__ --> handle_query" in mermaid_output
    assert "handle_query --> __end__" in mermaid_output

    print("All TASK-003 graph construction, execution, and visualization checks passed!")
