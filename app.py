from langgraph.graph.state import CompiledStateGraph

from src.graph import graph

VALIDATION_ERROR_MESSAGE = "Invalid query: Please enter a non-empty customer query."


def validate_query(raw_query: str) -> str:
    """Reject empty or whitespace-only queries before invoking the graph."""
    if not raw_query.strip():
        raise ValueError(VALIDATION_ERROR_MESSAGE)
    return raw_query


def run_support_query(
    raw_query: str,
    compiled_graph: CompiledStateGraph = graph,
) -> str:
    """Validate input, execute the LangGraph workflow, and return the response."""
    valid_query = validate_query(raw_query)
    final_state = compiled_graph.invoke({"query": valid_query})
    return final_state["response"]


def main() -> None:
    """Run the ResolveAI v0.1 single-query command-line interface."""
    print("ResolveAI v0.1\n")
    print("Welcome to ResolveAI Customer Support!")

    try:
        user_query = input("Enter your query:\n")
    except (EOFError, KeyboardInterrupt):
        print("\nSession cancelled.")
        return

    try:
        response = run_support_query(user_query)
    except ValueError as error:
        print(f"Validation error: {error}")
        return

    print(f"ResolveAI: {response}")
    print("Execution completed successfully.")


if __name__ == "__main__":
    main()
