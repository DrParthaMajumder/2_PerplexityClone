"""Agentic controller (structured layout).

Public entry: run_agentic(query, session_id=None, email=None, history=None)
- Uses agent.router.decide_search to determine path.
- If 'search': runs Tavily pipeline (search -> extract -> summarize).
- If 'direct': uses Gemini to answer without browsing/citations.
- If 'clarify': returns a clarifying question as a simple answer payload.
"""
from __future__ import annotations

from typing import Any, Dict, Optional
import re
import time
from uuid import uuid4

from .router import decide_search
from ..pipeline.pipeline import run_tavily_chain
from ..services.summarizer import _build_llm
from ..services.get_session_history import get_session_history
from ..services.save_tavily_result import save_tavily_result
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# Handles the “clarify” case where the system asks the user to clarify their query.
def _clarify_payload(question: str, query: str, session_id: Optional[str], email: Optional[str]) -> Dict[str, Any]:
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
    payload = _ensure_envelope(base, query=query, session_id=session_id, email=email)
    payload["used_search"] = False
    try:
        save_tavily_result(payload)
    except Exception:
        pass
    return payload

# Ensures every response has a consistent structure (a JSON envelope)
def _ensure_envelope(
    base: Dict[str, Any],
    query: str,
    session_id: Optional[str],
    email: Optional[str],
) -> Dict[str, Any]:
    # Derive summary if missing from summary_json.answer[0].text
    summary = base.get("summary")
    if not summary:
        try:
            ans = base.get("summary_json", {}).get("answer", [])
            if ans and isinstance(ans, list) and isinstance(ans[0], dict):
                summary = str(ans[0].get("text") or "").strip()
        except Exception:
            summary = None
    if summary is None:
        summary = ""

    # Simple defaults
    images = base.get("images") or []
    raw_results = base.get("raw_results") or []
    response_time = base.get("response_time")
    request_id = base.get("request_id") or str(uuid4())
    follow_up = base.get("follow_up_questions") if "follow_up_questions" in base else None
    summary_json = base.get("summary_json") or {"answer": [], "references": []}

    return {
        "query": query,
        "summary": summary,
        "images": images,
        "raw_results": raw_results,
        "response_time": response_time if response_time is not None else None,
        "request_id": request_id,
        "follow_up_questions": follow_up,
        "summary_json": summary_json,
        "session_id": session_id,
        "email": email,
    }


def _direct_answer(
    query: str,
    session_id: Optional[str] = None,
    email: Optional[str] = None,
    session_context: Optional[str] = None,
) -> Dict[str, Any]:
    start = time.perf_counter()
    llm = _build_llm(model="gemini-2.5-flash", temperature=0.3)
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "Answer directly without browsing, tools, or citations. Be concise and do not fabricate sources."
                " Use the provided session context only if relevant and do not contradict it.\n\n"
                "Session context (optional, newest first):\n{session_context}",
            ),
            ("human", "{query}"),
        ]
    )
    text = (prompt | llm | StrOutputParser()).invoke({"query": query or "", "session_context": session_context or ""}).strip()
    elapsed = time.perf_counter() - start
    rid = str(uuid4())
    return {
        "query": query,
        "summary": text,
        "images": [],
        "raw_results": [],
        "response_time": round(elapsed, 2),
        "request_id": rid,
        "follow_up_questions": None,
        "summary_json": {
            "answer": [{"type": "paragraph", "text": text, "citations": []}],
            "references": [],
        },
        "session_id": session_id,
        "email": email,
        "used_search": False,
    }


def _run_core(
    query: str,
    session_id: Optional[str] = None,
    email: Optional[str] = None,
    verbose: bool = False,
) -> Dict[str, Any]:
    # Build a compact session context from recent previous_conversations
    session_context: Optional[str] = None
    last_user_topic: Optional[str] = None
    if session_id:
        try:
            hist = get_session_history(session_id=session_id, limit=5)
            pcs = hist.get("previous_conversations") or hist.get("summaries") or []
            if pcs:
                lines = []
                for item in pcs:
                    if isinstance(item, dict):
                        u = str(item.get("user") or "").strip()
                        a = str(item.get("aiResponse") or "").strip()
                        if u or a:
                            lines.append(f"- User: {u}\n  Assistant: {a}")
                # newest first; take the most recent user topic if present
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
    # Detect follow-up phrasing (e.g., "again", "tell me more") and rewrite working query
    effective_query = query
    followup_re = re.compile(r"\b(again|tell me more|more|continue|elaborate|explain again|repeat|say it again)\b", re.IGNORECASE)
    if followup_re.search(query or "") and last_user_topic:
        # steer the model/search toward the last mentioned topic
        effective_query = f"{last_user_topic} (please explain again)"

    route = decide_search(query=effective_query)
    decision = route.get("decision")
    confidence = route.get("confidence")
    reason = route.get("reason")
    if verbose:
        print(f"[AgentRouter] decision={decision} confidence={confidence} reason={reason}")

    if decision == "search":
        if verbose:
            print("[AgentRouter] Executing Tavily pipeline (search path)")
        try:
            res = run_tavily_chain(
                query=effective_query,
                session_id=session_id,
                email=email,
                session_context=session_context,
            )
            base = res if isinstance(res, dict) else {}
        except Exception as e:
            msg = str(e) or "Summarization failed"
            lowered = msg.lower()
            if "resourceexhausted" in lowered or "quota" in lowered or "429" in lowered:
                msg = "LLM quota exceeded. Please try again later."
            base = {
                "summary": msg,
                "images": [],
                "raw_results": [],
                "response_time": None,
                "request_id": str(uuid4()),
                "follow_up_questions": None,
                "summary_json": {
                    "answer": [{"type": "paragraph", "text": msg, "citations": []}],
                    "references": [],
                },
            }
        payload = _ensure_envelope(base, query, session_id, email)
        payload["used_search"] = True
        try:
            save_tavily_result(payload)
        except Exception:
            pass
        return payload

    if decision == "direct":
        if verbose:
            print("[AgentRouter] Executing direct answer (no browsing)")
        payload = _direct_answer(effective_query, session_id=session_id, email=email, session_context=session_context)
        try:
            save_tavily_result(payload)
        except Exception:
            pass
        return payload

    return _clarify_payload(
        "Could you clarify what you want to know?", query=query, session_id=session_id, email=email
    )




def run_pipeline_router(
    query: str,
    session_id: Optional[str] = None,
    email: Optional[str] = None,
) -> Dict[str, Any]:
    return _run_core(query=query, session_id=session_id, email=email, verbose=True)
