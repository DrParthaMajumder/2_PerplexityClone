from __future__ import annotations

from typing import Any, Dict, Optional
from uuid import uuid4
import re
from src.app.services.tavilySearch.services.get_session_history import get_session_history

"""Utility helpers used by the Tavily LangGraph agent.

This module groups helpers into three concerns:
- Envelope builders: construct consistent response payloads.
- Tavily response helpers: validate and summarize Tavily-style results.
- Session context helpers: build context and effective queries from history.
"""

# ---------------------------------------------------------------------------
# Envelope builders
# ---------------------------------------------------------------------------

"""Return a minimal response envelope for clarification prompts."""

def _clarify_envelope(question: str, query: str, session_id: Optional[str], email: Optional[str]) -> Dict[str, Any]:
    base = {
        "summary_json": {
            "answer": [{"type": "paragraph", "text": question.strip(), "citations": []}],
            "references": [],
        },
        "images": [],
        "raw_results": [],
        "response_time": None,
        "request_id": str(uuid4()),
        "follow_up_questions": None,
    }
    return {
        "query": query,
        "summary": question.strip(),
        "images": base["images"],
        "raw_results": base["raw_results"],
        "response_time": base["response_time"],
        "request_id": base["request_id"],
        "follow_up_questions": base["follow_up_questions"],
        "summary_json": base["summary_json"],
        "session_id": session_id,
        "email": email,
        "used_search": False,
    }

"""Return a standard response envelope for a direct LLM answer."""
def _direct_envelope(query: str, session_id: Optional[str], email: Optional[str], text: str, elapsed: float) -> Dict[str, Any]:

    return {
        "query": query,
        "summary": text,
        "images": [],
        "raw_results": [],
        "response_time": round(elapsed, 2),
        "request_id": str(uuid4()),
        "follow_up_questions": None,
        "summary_json": {
            "answer": [{"type": "paragraph", "text": text, "citations": []}],
            "references": [],
        },
        "session_id": session_id,
        "email": email,
        "used_search": False,
    }

# ---------------------------------------------------------------------------
# Tavily response helpers
# ---------------------------------------------------------------------------

"""Validate a Tavily response and return its data or raise an error."""
def _ensure_ok(res: dict) -> dict:

    if res.get("status") == "ok" and res.get("data") is not None:
        return res["data"]
    raise RuntimeError(res.get("error") or "Unknown Tavily error")


"""Extract plain-text summary from a Perplexity-style summary_json dict."""
def _derive_summary(summary_json: dict | None) -> str:     
    if not isinstance(summary_json, dict):
        return ""
    try:
        ans = summary_json.get("answer", [])
        if ans and isinstance(ans, list) and isinstance(ans[0], dict):
            return str(ans[0].get("text") or "").strip()
    except Exception:
        pass
    return ""

# Final envelope for Tavily search + summary pipeline
"""Build the final search response envelope."""
def _finalize_search_envelope(query: str, summarized: dict, session_id: Optional[str], email: Optional[str]) -> Dict[str, Any]:  
    summary_json = summarized.get("summary_json") or {}
    summary = summarized.get("summary") or _derive_summary(summary_json)
    images = summarized.get("images") or []
    raw_results = summarized.get("raw_results") or []
    rid = str(uuid4())
    return {
        "query": query,
        "summary": summary or "",
        "images": images,
        "raw_results": raw_results,
        "response_time": None,
        "request_id": rid,
        "follow_up_questions": None,
        "summary_json": summary_json if isinstance(summary_json, dict) else {},
        "session_id": session_id,
        "email": email,
    }

# ---------------------------------------------------------------------------
# Session context helpers
# ---------------------------------------------------------------------------

"""Build session context and an effective query from history and follow-ups."""
def _build_session_context_and_effective_query(
    query: str,
    session_id: Optional[str],
    session_context: Optional[str],
) -> Dict[str, Any]:

    ctx = session_context
    last_user_topic: Optional[str] = None
    if session_id:
        try:
            hist = get_session_history(session_id=session_id, limit=5)
            pcs = hist.get("previous_conversations") or hist.get("summaries") or []
            if pcs:
                lines = []
                for item in pcs:
                    if isinstance(item, dict):
                        # accept both {user, aiResponse} and {query, summary} shapes
                        u = str(item.get("user") or item.get("query") or "").strip()
                        a = str(item.get("aiResponse") or item.get("summary") or "").strip()
                        if u or a:
                            lines.append(f"- User: {u}\n  Assistant: {a}")
                            # take the first non-empty user/query as topic if not already set
                            if not last_user_topic and u:
                                last_user_topic = u
                # only override ctx with built history if caller didn't already provide one
                if not ctx and lines:
                    built = "\n".join(lines)
                    if len(built) > 2000:
                        built = built[:2000]
                    ctx = built
        except Exception:
            # keep existing ctx (possibly provided by caller)
            ctx = session_context

    effective_query = query
    followup_re = re.compile(
        r"\b(again|tell me more|more|continue|elaborate|explain again|repeat|say it again)\b",
        re.IGNORECASE,
    )
    if followup_re.search(query or "") and last_user_topic:
        effective_query = f"{last_user_topic} (please explain again)"

    return {"session_context": ctx, "effective_query": effective_query}
