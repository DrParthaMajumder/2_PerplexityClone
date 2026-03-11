"""
Normalize raw Tavily API response into a compact dict used by downstream
summarization / RAG layers.

Purpose:
- Convert verbose Tavily search response into a concise, stable structure.

Input:
- Dict with keys like:
  - query
  - answer
  - images
  - results: list of items containing title, url, content, score
  - response_time
  - request_id
  - follow_up_questions

Output:
- Dict with keys:
  - query
  - summary
  - images
  - raw_results
  - response_time
  - request_id
  - follow_up_questions
"""

from typing import Any, Dict, List, Optional, TypedDict


# -----------------------------
# Typed schema for each result
# -----------------------------
class TavilyResult(TypedDict):
    title: Optional[str]
    url: Optional[str]
    content: Optional[str]
    score: Optional[float]


# -----------------------------
# Main extractor function
# -----------------------------
def extract_tavily_fields(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract summary, images, and normalized search results
    from Tavily raw API response.
    """

    # Defensive guard for malformed / empty responses
    if not data or "results" not in data:
        return {
            "query": None,
            "summary": None,
            "images": [],
            "raw_results": [],
            "response_time": None,
            "request_id": None,
            "follow_up_questions": None,
        }

    # Typed list comprehension for result normalization
    raw_results: List[TavilyResult] = [
        {
            "title": item.get("title"),
            "url": item.get("url"),
            "content": item.get("content"),
            "score": item.get("score"),
        }
        for item in data.get("results", [])
    ]

    return {
        "query": data.get("query"),
        "summary": data.get("answer"),
        "images": data.get("images", []),
        "raw_results": raw_results,
        "response_time": data.get("response_time"),
        "request_id": data.get("request_id"),
        "follow_up_questions": data.get("follow_up_questions"),
    }
