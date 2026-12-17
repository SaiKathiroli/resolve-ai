# ResolveAI v0.1 graph architecture

ResolveAI v0.1 runs a single-step, deterministic LangGraph workflow. The CLI validates the query before invoking the compiled graph and prints the response from the final state.

## Compiled graph topology

The following Mermaid diagram comes from `src.graph.get_graph_mermaid()`.

```mermaid
---
config:
  flowchart:
    curve: linear
---
graph TD;
	__start__([<p>__start__</p>]):::first
	handle_query(handle_query)
	__end__([<p>__end__</p>]):::last
	__start__ --> handle_query;
	handle_query --> __end__;
	classDef default fill:#f2f0ff,line-height:1.2
	classDef first fill-opacity:0
	classDef last fill:#bfb6fc
```

## Components

| Component | Responsibility |
| --- | --- |
| State schema | `SupportState` declares `query: str` as required and `response: str` as optional. |
| Processing node | `handle_query` reads the query and returns a new dictionary containing only the acknowledgement in `response`. |
| Static edges | `START` schedules `handle_query`, which then leads to `END`. |
| Compiled graph | LangGraph applies the partial update, preserves the original query, and returns the combined state. Every invocation starts with its own input. |
| Terminal interface | `app.py` rejects blank input before invoking the graph and handles one query per run. |
