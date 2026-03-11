"""Routing logic to decide whether to browse (Tavily) or answer directly.

This module exposes `decide_search(query, history=None)` which returns a dict:
  {
    "decision": "search" | "direct" | "clarify",
    "confidence": float,
    "reason": str,
  }

Heuristics are applied first. If inconclusive, an optional small LLM classifier
(Gemini) is used depending on environment flags.
"""
from __future__ import annotations

import os
import re
from typing import Any, Dict, Optional

from dotenv import load_dotenv

try:
    # Reuse the same Gemini builder used by summarizer to avoid duplicate config
    from src.app.services.tavilySearch.services.summarizer import _build_llm  # type: ignore
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import StrOutputParser
    GEMINI_AVAILABLE = True
except Exception:
    # If LangChain Google provider isn't available, skip LLM routing
    _build_llm = None  # type: ignore
    GEMINI_AVAILABLE = False

load_dotenv()

_GREETING_RE = re.compile(
    r"^(hi|hello|hey|yo|how are you|good (morning|afternoon|evening)|thanks|thank you|sup|what's up|i am\b|i'm\b|my name is\b)[!.? ]*$",
    re.IGNORECASE,
)
_RECENCY_CUES_RE = re.compile(
    r"\b(latest|today|current|as of|news|breaking|update|recent|now)\b|\b(cite|sources?|links?)\b",
    re.IGNORECASE,
)

# Normalize a query for small-talk detection
def _normalize_small_talk(q: str) -> str:
    """Lowercase and remove non-letters/spaces for robust small-talk matching."""
    ql = (q or "").lower()
    ql = re.sub(r"[^a-z\s]", "", ql)
    ql = re.sub(r"\s+", " ", ql).strip()
    return ql

# Detect small talk
def _is_small_talk(q: str) -> bool:
    """Broad small-talk detector (greetings, pleasantries, simple self-intros)."""
    qn = _normalize_small_talk(q)
    if not qn:
        return False
    small_set = {
        "hi",
        "hello",
        "hey",
        "yo",
        "hi there",
        "hello there",
        "good morning",
        "good afternoon",
        "good evening",
        "thanks",
        "thank you",
        "sup",
        "whats up",
        "how are you",
    }
    if qn in small_set:
        return True
    # Simple self-intro patterns
    if qn.startswith("i am ") or qn.startswith("im ") or qn.startswith("my name is "):
        return True
    return False


# Determine if the query “looks like a topic”
def _looks_like_topic(q: str) -> bool:
    """Heuristic to detect topic/info queries to route to search.
    Treat short topic phrases and common info questions as topics.
    """
    if not q:
        return False
    # Avoid URLs or obvious navigational inputs
    if re.search(r"https?://|www\\.", q, re.IGNORECASE):
        return False
    # Common info-question starters
    if re.search(r"\b(what is|what are|explain|overview|tutorial|guide|definition|difference between|how does|how do)\b", q, re.IGNORECASE):
        return True
    # Alphabetic token count for short topic phrases
    words = re.findall(r"[A-Za-z]{2,}", q)
    if not words:
        return False
    return 1 <= len(words) <= 6


# Make a decision based on heuristics
def _heuristic_decision(query: str) -> Optional[Dict[str, Any]]:
    q = (query or "").strip()
    if not q:
        return {"decision": "clarify", "confidence": 0.9, "reason": "Empty query"}
    # Robust small-talk detection first
    if _GREETING_RE.match(q) or _is_small_talk(q):
        return {"decision": "direct", "confidence": 0.95, "reason": "Greeting/pleasantry"}
    # Short inputs that are not greetings should be treated as topic keywords -> search
    if len(q) <= 3:
        return {"decision": "search", "confidence": 0.75, "reason": "Short keyword/topic"}
    # Explicit recency/citation cues -> search
    if _RECENCY_CUES_RE.search(q):
        return {"decision": "search", "confidence": 0.85, "reason": "Recency/citation cues"}
    # Topic/info queries -> search
    if _looks_like_topic(q):
        return {"decision": "search", "confidence": 0.8, "reason": "Topic/info query"}
    # Inconclusive
    return None

# Classifier fallback (LLM-based)
def _classifier_decision(query: str, threshold: float) -> Dict[str, Any]:
    if not GEMINI_AVAILABLE or _build_llm is None:
        # If no LLM available, default to search to satisfy topic-first browsing strategy
        return {"decision": "search", "confidence": 0.6, "reason": "LLM router unavailable"}

    llm = _build_llm(model=os.getenv("ROUTER_MODEL", "gemini-2.5-flash"), temperature=0.0)
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "Classify whether to browse (search) or answer directly (direct). "
                "Return STRICT minified JSON: {{\"decision\":\"search|direct\",\"confidence\":0..1,\"reason\":string}}."
            ),
            (
                "human",
                "Query: {query}\n\nRules:\n- Choose 'search' for topics/info queries (including timeless/general knowledge), time-sensitive questions, or when sources/links/citations may be needed.\n"
                "- Choose 'direct' only for greetings and small talk."
            ),
        ]
    )
    raw = (prompt | llm | StrOutputParser()).invoke({"query": query or ""})
    # Very defensive parse
    import json

    try:
        data = json.loads(raw)
        decision = data.get("decision")
        confidence = float(data.get("confidence", 0))
        reason = str(data.get("reason") or "")
        if decision not in ("search", "direct"):
            raise ValueError("bad decision")
        if confidence < threshold:
            return {"decision": "clarify", "confidence": confidence, "reason": reason or "Low confidence"}
        return {"decision": decision, "confidence": confidence, "reason": reason}
    except Exception:
        return {"decision": "search", "confidence": 0.55, "reason": "Classifier parse failure"}

# Public API: decide_search()
def decide_search(query: str, history: Optional[list] = None) -> Dict[str, Any]:
    """Public entry. Returns decision dict used by controller.

    Environment variables:
      - ROUTER_THRESHOLD (float, default 0.65)
      - ROUTER_ENABLE_CLASSIFIER (bool-ish, default true)
    """
    threshold = float(os.getenv("ROUTER_THRESHOLD", "0.65"))
    use_classifier = os.getenv("ROUTER_ENABLE_CLASSIFIER", "true").lower() in {"1", "true", "yes", "on"}

    # Heuristics first
    h = _heuristic_decision(query)
    if h is not None:
        return h

    # Classifier fallback
    if use_classifier:
        return _classifier_decision(query, threshold)

    # Default behavior: prefer search for topics if classifier is disabled
    return {"decision": "search", "confidence": 0.6, "reason": "Classifier disabled"}
