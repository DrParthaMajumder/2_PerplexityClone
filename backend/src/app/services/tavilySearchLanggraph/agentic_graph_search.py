"""
🌐 High-Level Overview of Agentic LangGraph

This file builds a small agent using LangGraph that intelligently routes
each user query into one of three paths:

    ✅ Direct LLM answer (no web browsing)
    ✅ Search pipeline (Tavily → extract → summarize with Gemini)
    ✅ Clarify question (ask user for more details)

The agent reproduces the behavior of your existing controller + router
architecture, but implements it inside a LangGraph flow. It reuses
your existing services (router, Tavily search, extractor, summarizer,
result saver) without modifying any other files.

Overall: a clean, session-aware, Perplexity-like agent that determines
whether to answer directly, perform a search, or request clarification.
"""
from __future__ import annotations
from typing import Any, Dict, Optional
from uuid import uuid4
import time
import re

# Router
from src.app.services.tavilySearch.agent.router import decide_search

# Direct answer LLM builder (same as your summarizer uses)
from src.app.services.tavilySearch.services.summarizer import _build_llm
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

""" Inline search pipeline imports """
from src.app.services.tavilySearch.services.tavily_search import tavily_search
from src.app.services.tavilySearch.services.extract_fields import extract_tavily_fields
from src.app.services.tavilySearch.services.summarizer import summarize_using_gemeni
from src.app.services.tavilySearch.services.save_tavily_result import save_tavily_result

""" LangGraph-specific utilities (envelopes, context builder) """
from src.app.services.tavilySearchLanggraph.utils.langgraph_utils import (
    _clarify_envelope,
    _direct_envelope,
    _ensure_ok,
    _finalize_search_envelope,
    _build_session_context_and_effective_query,
)

# Optional dependency: LangGraph
try:
    from langgraph.graph import StateGraph, END
except Exception as e:  # pragma: no cover
    StateGraph = None  # type: ignore
    END = None  # type: ignore
    _IMPORT_ERROR = e
else:
    _IMPORT_ERROR = None


# ----- Build Agentic Graph -----

# Build and compile the LangGraph agent that routes between direct, search, and clarify paths.
def _build_agentic_graph():
    if StateGraph is None:
        raise RuntimeError("langgraph is not installed. Please install 'langgraph' to use the agentic graph.")

    graph = StateGraph(dict)  # state: {query, session_id, email, session_context, result}

    # Nodes
    # Entry node: enriches state with session_context/effective_query and decides which branch to take.
    def node_route(state: dict) -> dict:
        q = state.get("query") or ""
        sess_id = state.get("session_id")
        sess_ctx = state.get("session_context")
        ctx_info = _build_session_context_and_effective_query(q, sess_id, sess_ctx)
        # update state with enriched context and effective query
        state["session_context"] = ctx_info.get("session_context")
        state["_effective_query"] = ctx_info.get("effective_query") or q
        # lightweight debug info
        state["_debug_ctx_info"] = {
            "has_session_context": bool(ctx_info.get("session_context")),
            "effective_query": state["_effective_query"],
        }
        # console debug: show what context and effective query are being used
        try:
            preview_ctx = state["session_context"] or ""
            if isinstance(preview_ctx, str) and len(preview_ctx) > 200:
                preview_ctx = preview_ctx[:200] + "..."
            print("[LanggraphAgent] session_id=", sess_id,
                  " has_ctx=", bool(state["session_context"]),
                  " effective_query=", state["_effective_query"],
                  " ctx_preview=", preview_ctx)
        except Exception:
            pass
        route = decide_search(query=state["_effective_query"])
        state["_decision"] = route.get("decision")
        state["_confidence"] = route.get("confidence")
        state["_reason"] = route.get("reason")
        return state

    # Direct-answer node: uses LLM without web search, then saves the result.
    def node_direct(state: dict) -> dict:
        # original user query is kept for the payload; effective_query steers the model
        q = state.get("query") or ""
        eff_q = state.get("_effective_query") or q
        sess_id = state.get("session_id")
        email = state.get("email")
        session_context = state.get("session_context") or ""
        start = time.perf_counter()
        llm = _build_llm(model="gemini-2.5-flash", temperature=0.3)
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "Answer directly without browsing, tools, or citations. Be concise and do not fabricate sources. "
                    "Use the provided session context only if relevant and do not contradict it.\n\n"
                    "Session context (optional, newest first):\n{session_context}",
                ),
                ("human", "{query}"),
            ]
        )
        text = (prompt | llm | StrOutputParser()).invoke({"query": eff_q, "session_context": session_context}).strip()
        elapsed = time.perf_counter() - start
        payload = _direct_envelope(q, sess_id, email, text, elapsed)
        # attach debug info to see what the graph actually used
        if "_debug_ctx_info" in state:
            payload["_debug_ctx_info"] = state["_debug_ctx_info"]
        state["result"] = payload
        try:
            save_tavily_result(payload)
        except Exception:
            pass
        return state

    # Search pipeline node: runs Tavily search + extraction + summarization, then saves the result.
    def node_search_pipeline(state: dict) -> dict:
        # original user query is kept in the payload; effective_query steers search
        q = state.get("query") or ""
        eff_q = state.get("_effective_query") or q
        sess_id = state.get("session_id")
        email = state.get("email")
        session_context = state.get("session_context")
        # 1) Search using the effective query so follow-ups like "explain again" reuse context
        res = tavily_search(query=eff_q)
        # 2) Ensure OK and unwrap data
        data = _ensure_ok(res)
        # 3) Extract fields
        extracted = extract_tavily_fields(data)
        # 4) Summarize with Gemini, including session_context
        items = (extracted.get("raw_results") or [])
        titles = [(it.get("title") or "").strip() for it in items]
        contents = [(it.get("content") or "").strip() for it in items]
        urls = [(it.get("url") or "").strip() for it in items]
        gen_summary_json = summarize_using_gemeni(
            query=extracted.get("query") or eff_q,
            titles=titles,
            contents=contents,
            urls=urls,
            session_context=session_context,
        )
        summarized = {**extracted, "summary_json": gen_summary_json}
        # 5) Finalize envelope and mark used_search
        payload = _finalize_search_envelope(query=q, summarized=summarized, session_id=sess_id, email=email)
        payload["used_search"] = True
        if "_debug_ctx_info" in state:
            payload["_debug_ctx_info"] = state["_debug_ctx_info"]
        state["result"] = payload
        try:
            save_tavily_result(payload)
        except Exception:
            pass
        return state

    # Clarify node: returns a minimal envelope asking the user to clarify their query.
    def node_clarify(state: dict) -> dict:
        q = state.get("query") or ""
        sess_id = state.get("session_id")
        email = state.get("email")
        payload = _clarify_envelope("Could you clarify what you want to know?", q, sess_id, email)
        state["result"] = payload
        try:
            save_tavily_result(payload)
        except Exception:
            pass
        return state

    # Terminal node: no-op, used to mark graph completion.
    def node_end(state: dict) -> dict:
        return state

    # Wire up
    graph.add_node("route", node_route)
    graph.add_node("direct", node_direct)
    graph.add_node("search_pipeline", node_search_pipeline)
    graph.add_node("clarify", node_clarify)
    graph.add_node("done", node_end)

    graph.set_entry_point("route")

    # Conditional branching after route
    def choose_branch(state: dict) -> str:
        d = (state.get("_decision") or "").lower()
        if d == "direct":
            return "direct"
        if d == "search":
            return "search_pipeline"
        return "clarify"

    graph.add_conditional_edges("route", choose_branch, {
        "direct": "direct",
        "search_pipeline": "search_pipeline",
        "clarify": "clarify",
    })

    # All branches go to done -> END
    graph.add_edge("direct", "done")
    graph.add_edge("search_pipeline", "done")
    graph.add_edge("clarify", "done")
    graph.add_edge("done", END)

    return graph.compile()


# Public entry point: run the compiled LangGraph agent and return the final result envelope.
def run_agentic_graph(
    query: str,
    session_id: Optional[str] = None,
    email: Optional[str] = None,
    session_context: Optional[str] = None,
) -> Dict[str, Any]:
    """Run the agentic LangGraph and return the final envelope in state['result']."""
    app = _build_agentic_graph()
    init = {
        "query": query,
        "session_id": session_id,
        "email": email,
        "session_context": session_context,
    }
    out = app.invoke(init)
    return out.get("result") or {}
