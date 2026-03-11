"""Tavily search service (authoritative module under services/).

 - Purpose: Thin wrapper around TavilyClient.search with sane defaults and
   normalized return shape.
 - Requires: Environment variable `TAVILY_API_KEY` (loaded via python-dotenv).
 - Params:
   - query: Search query string.
   - max_results: Max number of results to return.
   - search_depth: "basic" or "advanced" depth for the search.
   - include_answer: Whether to include a synthesized answer in results.
   - include_images: Whether to include image results.
 - Returns:
   - dict: {"status": "ok"|"error", "data": Any|None, "error": str|None}
"""
import os
import time
from typing import Literal

from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()


_TAVILY_CLIENT: TavilyClient | None = None
_CACHE: dict[tuple, tuple[float, dict]] = {}


def _get_tavily_client(api_key: str) -> TavilyClient:
    global _TAVILY_CLIENT
    if _TAVILY_CLIENT is None:
        _TAVILY_CLIENT = TavilyClient(api_key=api_key)
    return _TAVILY_CLIENT


def _normalize_query(query: str) -> str:
    return " ".join((query or "").lower().split()).strip()


def tavily_search(
    query: str,
    max_results: int = 3,
    search_depth: Literal["basic", "advanced"] = "advanced",
    include_answer: bool = True,
    include_images: bool = True,
) -> dict:
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return {"status": "error", "data": None, "error": "Missing TAVILY_API_KEY"}

    ttl_s = int(os.getenv("TAVILY_CACHE_TTL_SECONDS", "600") or "600")
    if ttl_s > 0:
        key = (
            _normalize_query(query),
            int(max_results),
            str(search_depth),
            bool(include_answer),
            bool(include_images),
        )
        now = time.time()
        hit = _CACHE.get(key)
        if hit is not None:
            expires_at, cached = hit
            if expires_at > now:
                return {"status": "ok", "data": cached, "error": None}
            _CACHE.pop(key, None)
    try:
        client = _get_tavily_client(api_key=api_key)
        data = client.search(
            query,
            search_depth=search_depth,
            max_results=max_results,
            include_answer=include_answer,
            include_images=include_images,
        )
        if ttl_s > 0:
            _CACHE[key] = (time.time() + ttl_s, data)
        return {"status": "ok", "data": data, "error": None}
    except Exception as e:
        return {"status": "error", "data": None, "error": str(e)}


if __name__ == "__main__":
    import json

    test_query = "deep learning"
    print(f"Testing tavily_search with query: {test_query!r}")
    result = tavily_search(test_query)
    print(json.dumps(result, indent=2))
