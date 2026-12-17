from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from src.state import SupportState


def handle_query(state: SupportState) -> dict[str, str]:
    """Generate a deterministic acknowledgement for the incoming customer query."""
    customer_query = state["query"]
    return {"response": f"We received your query: {customer_query}"}


def build_graph() -> CompiledStateGraph:
    """Construct and compile the linear ResolveAI v0.1 StateGraph."""
    builder = StateGraph(SupportState)
    builder.add_node("handle_query", handle_query)
    builder.add_edge(START, "handle_query")
    builder.add_edge("handle_query", END)
    return builder.compile()


def get_graph_mermaid(compiled_graph: CompiledStateGraph | None = None) -> str:
    """Generate the local Mermaid diagram for the compiled graph."""
    target_graph = graph if compiled_graph is None else compiled_graph
    return target_graph.get_graph().draw_mermaid()


graph = build_graph()
