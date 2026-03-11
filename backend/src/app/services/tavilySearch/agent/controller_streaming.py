from __future__ import annotations

import logging
import time
from typing import Any, Dict, Generator, Optional
from uuid import uuid4

from src.app.services.tavilySearch.agent.router import decide_search
from src.app.services.tavilySearch.agent.utils.query_helpers import (
    _ensure_envelope,
    _is_followup_query,
    _obvious_route,
)
from src.app.services.tavilySearch.pipeline.pipeline_streaming import run_tavily_chain_streaming
from src.app.services.tavilySearch.services.get_session_history import get_session_history
from src.app.services.tavilySearch.services.save_tavily_result import save_tavily_result
from src.app.services.tavilySearch.services.sse import sse_event
from src.app.services.tavilySearch.services.summarizer_streaming import direct_answer_stream


logger = logging.getLogger(__name__)


def run_pipeline_router_streaming(
    query: str,
    session_id: Optional[str] = None,
    email: Optional[str] = None,
    verbose: bool = False,
) -> Generator[str, None, None]: # Generator[YIELD_TYPE, SEND_TYPE, RETURN_TYPE]
    start = time.perf_counter()
    sid = session_id or str(uuid4())
    yield sse_event("status", {"phase": "routing"})

    session_context: Optional[str] = None
    last_user_topic: Optional[str] = None

    wants_history = bool(sid) and _is_followup_query(query)
    if wants_history:
        try:
            hist = get_session_history(session_id=sid, limit=5)
            pcs = hist.get("previous_conversations") or hist.get("summaries") or []
            if pcs:
                lines = []
                for item in pcs:
                    if isinstance(item, dict):
                        u = str(item.get("user") or "").strip()
                        a = str(item.get("aiResponse") or "").strip()
                        if u or a:
                            lines.append(f"- User: {u}\n  Assistant: {a}")
                try:
                    if isinstance(pcs[0], dict):
                        last_user_topic = str(pcs[0].get("user") or "").strip()
                except Exception:
                    last_user_topic = None
                if lines:
                    ctx = "\n".join(lines)
                    if len(ctx) > 2000:
                        ctx = ctx[:2000]
                    session_context = ctx
        except Exception:
            session_context = None

    effective_query = query
    if wants_history and last_user_topic:
        effective_query = f"{last_user_topic} (please explain again)"

    route = _obvious_route(effective_query)
    if route is None:
        route = decide_search(query=effective_query)

    decision = route.get("decision")
    confidence = route.get("confidence")
    reason = route.get("reason")

    if decision == "direct":
        yield sse_event("status", {"phase": "answering"})
        parts = []
        for chunk in direct_answer_stream(effective_query, session_context=session_context):
            parts.append(chunk)
            yield sse_event("delta", {"text": chunk})
        text = "".join(parts).strip()
        elapsed = time.perf_counter() - start
        payload: Dict[str, Any] = {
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
            "session_id": sid,
            "email": email,
            "used_search": False,
        }
        try:
            save_tavily_result(payload)
        except Exception:
            pass
        yield sse_event("final", payload)
        return

    if decision == "search":
        summarized: Dict[str, Any] = {}
        gen = run_tavily_chain_streaming(
            query=effective_query,
            session_id=sid,
            email=email,
            session_context=session_context,
        )
        while True:
            try:
                evt = next(gen)
                if isinstance(evt, str):
                    yield evt
            except StopIteration as e:
                summarized = e.value if isinstance(getattr(e, "value", None), dict) else {}
                break

        payload = _ensure_envelope(summarized, query=query, session_id=sid, email=email)
        payload["used_search"] = True
        try:
            save_tavily_result(payload)
        except Exception:
            pass
        yield sse_event("final", payload)
        return

    # clarify
    payload = _ensure_envelope(
        {
            "summary_json": {
                "answer": [{"type": "paragraph", "text": "Could you clarify what you want to know?", "citations": []}],
                "references": [],
            },
            "images": [],
            "raw_results": [],
            "response_time": None,
            "request_id": str(uuid4()),
            "follow_up_questions": None,
        },
        query=query,
        session_id=sid,
        email=email,
    )
    payload["used_search"] = False
    try:
        save_tavily_result(payload)
    except Exception:
        pass
    yield sse_event("final", payload)

