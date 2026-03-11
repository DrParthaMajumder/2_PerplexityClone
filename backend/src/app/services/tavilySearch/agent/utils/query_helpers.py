
from __future__ import annotations

import re
from typing import Any, Dict, Optional
from uuid import uuid4


def _is_followup_query(query: str) -> bool:
    q = (query or "").strip()
    if not q:
        return False
    followup_re = re.compile(
        r"\b(again|tell me more|more|continue|elaborate|explain again|repeat|say it again|it|that|those|they|this)\b",
        re.IGNORECASE,
    )
    return bool(followup_re.search(q))


def _obvious_route(query: str) -> Optional[Dict[str, Any]]:
    q = (query or "").strip()
    if not q:
        return {"decision": "clarify", "confidence": 0.9, "reason": "Empty query"}

    small_talk_re = re.compile(
        r"^(hi|hello|hey|yo|thanks|thank you|sup|what's up|whats up|how are you)[!.? ]*$",
        re.IGNORECASE,
    )
    if small_talk_re.match(q):
        return {"decision": "direct", "confidence": 0.95, "reason": "Small talk"}

    recency_or_citation_re = re.compile(
        r"\b(latest|today|current|as of|news|breaking|update|recent|now)\b|\b(cite|sources?|links?)\b",
        re.IGNORECASE,
    )
    if recency_or_citation_re.search(q):
        return {"decision": "search", "confidence": 0.9, "reason": "Recency/citation cues"}

    if len(q) <= 3:
        return {"decision": "search", "confidence": 0.75, "reason": "Short keyword/topic"}

    return None


def _ensure_envelope(
    base: Dict[str, Any],
    query: str,
    session_id: Optional[str],
    email: Optional[str],
) -> Dict[str, Any]:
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
