"""
Advanced iterative research service using Tavily.

This module exposes `tavily_research(query, ...)` which performs multi-round
web research with Tavily, deduplicates and ranks results, and returns a
structured report suitable for a Perplexity-style "Research" mode.

Inputs (only `query` is required; others have sensible backend defaults):
- query: The user's research question.
- max_results: Per-call result cap for Tavily (default: 8).
- search_depth: Tavily search mode "basic"|"advanced" (default: "advanced").
- include_answer: Ask Tavily to synthesize an answer to seed the summary (default: True).
- rounds: How many iterative query rounds to perform (default: 2).
- include_images: Whether to request images from Tavily (default: False).

Output format:
{
  "status": "ok"|"error",
  "data": {
    "outline": [...],
    "sections": [
      {"title": "Overview", "items": [{"claim": str, "citations": [url]}]},
      {"title": "Key Findings", "items": [{"claim": str, "citations": [url]}]},
      {"title": "Evidence", "items": [{"claim": str, "citations": [url]}]}
    ],
    "sources": [{"title": str, "url": str, "domain": str, "published_at": str|null, "relevance": str}],
    "summary": str
  },
  "error": str|null
}
"""

import os
import re
from typing import Dict, List, Optional, Tuple, Literal
from datetime import datetime
from urllib.parse import urlparse
from tavily import TavilyClient
import os
import re
from typing import Dict, List, Optional, Tuple, Literal
from datetime import datetime
from urllib.parse import urlparse
from tavily import TavilyClient


def _domain(url: str) -> str:
    try:
        return urlparse(url).hostname or ""
    except Exception:
        return ""


def _parse_date(s: Optional[str]) -> Optional[datetime]:
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception:
        return None


def _first_sentence(text: str) -> str:
    if not text:
        return ""
    m = re.split(r"(?<=[.!?])\s+", text.strip())
    return m[0].strip() if m else text.strip()


def _dedupe_results(items: List[Dict]) -> List[Dict]:
    seen: set = set()
    out: List[Dict] = []
    for it in items:
        url = it.get("url") or ""
        title = (it.get("title") or "").strip().lower()
        key = (title[:120], _domain(url))
        if key in seen:
            continue
        seen.add(key)
        out.append(it)
    return out


def _rank_results(items: List[Dict]) -> List[Dict]:
    def keyfn(it: Dict) -> Tuple[float, float]:
        score = float(it.get("score") or 0.0)
        dt = _parse_date(it.get("published_date"))
        ts = dt.timestamp() if dt else 0.0
        return (score, ts)

    return sorted(items, key=keyfn, reverse=True)


def _expand_queries(base: str, results: List[Dict]) -> List[str]:
    qs: List[str] = [base]
    qs.append(f"{base} overview and key points")
    qs.append(f"{base} pros and cons")
    qs.append(f"{base} latest updates")
    ents: List[str] = []
    for r in results[:6]:
        t = r.get("title") or ""
        for w in re.findall(r"[A-Z][A-Za-z0-9\-]{2,}(?:\s+[A-Z][A-Za-z0-9\-]{2,})*", t):
            if len(w) <= 64:
                ents.append(w)
    ents = list(dict.fromkeys(ents))[:4]
    for e in ents:
        qs.append(f"{base} {e}")
    return list(dict.fromkeys([q.strip() for q in qs if q.strip()]))[:8]


def tavily_research(
    query: str,
    max_results: int = 8,
    search_depth: Literal["basic", "advanced"] = "advanced",
    include_answer: bool = True,
    rounds: int = 2,
    include_images: bool = False,
) -> Dict:
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return {"status": "error", "data": None, "error": "Missing TAVILY_API_KEY"}
    try:
        client = TavilyClient(api_key=api_key)
        all_results: List[Dict] = []
        answers: List[str] = []

        seed_queries: List[str] = [query]
        for r in range(max(1, rounds)):
            batch: List[str] = (
                seed_queries if r == 0 else _expand_queries(query, all_results)
            )
            used: set = set()
            for q in batch:
                if q in used:
                    continue
                used.add(q)
                data = client.search(
                    q,
                    search_depth=search_depth,
                    max_results=max_results,
                    include_answer=include_answer,
                    include_images=include_images,
                )
                if isinstance(data, dict):
                    ans = data.get("answer")
                    if ans:
                        answers.append(str(ans))
                    res = data.get("results") or []
                    if isinstance(res, list):
                        all_results.extend(res)

        all_results = _dedupe_results(all_results)
        ranked = _rank_results(all_results)

        top = ranked[: max(10, max_results)]
        claims: List[Dict] = []
        for it in top[:8]:
            content = it.get("content") or it.get("snippet") or ""
            sent = _first_sentence(content)
            if not sent:
                continue
            claims.append(
                {
                    "claim": sent[:240],
                    "citations": [it.get("url")],
                }
            )

        sources: List[Dict] = []
        for it in top:
            sources.append(
                {
                    "title": it.get("title"),
                    "url": it.get("url"),
                    "domain": _domain(it.get("url") or ""),
                    "published_at": it.get("published_date"),
                    "relevance": "high" if it in top[:5] else "medium",
                }
            )

        summary: str = ""
        if answers:
            summary = _first_sentence(answers[0])[:400]
        elif top:
            summary = _first_sentence((top[0].get("content") or ""))[:400]

        report = {
            "outline": [
                "Overview",
                "Key Findings",
                "Evidence",
                "Sources",
            ],
            "sections": [
                {
                    "title": "Overview",
                    "items": (
                        [
                            {
                                "claim": summary,
                                "citations": [top[0].get("url")] if top else [],
                            }
                        ]
                        if summary
                        else []
                    ),
                },
                {
                    "title": "Key Findings",
                    "items": claims,
                },
                {
                    "title": "Evidence",
                    "items": [
                        {
                            "claim": (it.get("content") or it.get("snippet") or "")[
                                :400
                            ],
                            "citations": [it.get("url")],
                        }
                        for it in top[:6]
                        if (it.get("content") or it.get("snippet"))
                    ],
                },
            ],
            "sources": sources,
            "summary": summary,
        }

        return {"status": "ok", "data": report, "error": None}
    except Exception as e:
        return {"status": "error", "data": None, "error": str(e)}
