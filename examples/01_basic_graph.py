from typing import TypedDict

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


if __name__ == "__main__":
    # AC-M01-03: Construct an initial state with the required query.
    initial_state: SupportState = {
        "query": "Where is my order?",
    }
    state_snapshot = dict(initial_state)

    # AC-M01-04: Execute the node independently.
    node_output = handle_query(initial_state)

    print("Initial state (after node call):", initial_state)
    print("Node partial output:            ", node_output)

    assert node_output == {
        "response": "We received your query: Where is my order?",
    }, f"Unexpected node output: {node_output}"

    # AC-M01-05: The node returns only the response field.
    assert list(node_output) == ["response"], (
        f"Expected partial update with only 'response', got {list(node_output)}"
    )

    # AC-M01-06: The original state is unchanged after processing.
    assert initial_state == state_snapshot, (
        f"Input state was mutated. Before: {state_snapshot}, after: {initial_state}"
    )

    # FR-M01-07: Acknowledgements are deterministic across inputs and repeated calls.
    assert handle_query(initial_state) == node_output
    assert handle_query({"query": "I want a refund."}) == {
        "response": "We received your query: I want a refund.",
    }
    assert handle_query({"query": "Hello"}) == {
        "response": "We received your query: Hello",
    }

    print("All TASK-002 standalone checks passed!")
