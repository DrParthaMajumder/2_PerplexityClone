"""
LangGraph-based Tavily search pipeline.

This package provides a graph-driven variant of your existing tavilySearch pipeline
that reuses the same service functions (tavily_search, extract_tavily_fields,
summarize_using_gemeni) but wires them together using LangGraph.

Entry point:
- run_tavily_graph(query: str, session_id: str | None = None, email: str | None = None, session_context: str | None = None) -> dict

Note: Requires the `langgraph` package. If it's not installed, an informative
RuntimeError will be raised at runtime.
"""
