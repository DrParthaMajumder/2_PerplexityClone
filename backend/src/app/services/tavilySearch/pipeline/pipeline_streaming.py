"""pipeline_streaming.py

Purpose
- This module implements the **HTTP/SSE streaming layer (pipeline side)** for the Tavily search
  + summarize flow.

How it fits in the streaming stack
- The end-to-end streaming path typically looks like:
  - LLM streaming (internal): `summarizer_streaming.py` yields plain text chunks from `chain.stream(...)`.
  - SSE/HTTP streaming (external): this pipeline converts those chunks (and other metadata) into
    Server-Sent Events via `sse_event(...)` and yields them to the controller/router.
- A FastAPI route wraps the controller/pipeline generator in a `StreamingResponse`, so each yield
  becomes bytes sent to the browser immediately.

Event contract emitted by this pipeline
- `status`: progress phases (e.g. {"phase": "searching"}, {"phase": "summarizing"})
- `sources`: source metadata for the UI (raw search results + images)
- `delta`: incremental answer text chunks ({"text": "..."}) forwarded from the LLM streaming layer
- `error`: terminal error signal if Tavily search fails

Return value
- The generator yields SSE-formatted strings during execution and returns a final Python dict
  (the summarized payload) via `StopIteration.value`. The controller typically wraps that into
  a final SSE `final` event for the frontend.
"""

from __future__ import annotations

from typing import Any, Dict, Generator, Optional

from src.app.services.tavilySearch.services.tavily_search import tavily_search
from src.app.services.tavilySearch.services.extract_fields import extract_tavily_fields
from src.app.services.tavilySearch.services.sse import sse_event
from src.app.services.tavilySearch.services.summarizer_streaming import summarize_text_stream


def run_tavily_chain_streaming(
    query: str,
    session_id: str | None = None,
    email: str | None = None,
    session_context: str | None = None,
) -> Generator[str, None, Dict[str, Any]]:
    yield sse_event("status", {"phase": "searching"})
    res = tavily_search(query=query)
    if res.get("status") != "ok" or res.get("data") is None:
        yield sse_event("error", {"message": res.get("error") or "Unknown Tavily error"})
        return {}

    data = res["data"]
    extracted = extract_tavily_fields(data)

    raw_results = extracted.get("raw_results") or []
    yield sse_event(
        "sources",
        {
            "raw_results": raw_results,
            "images": extracted.get("images") or [],
        },
    )

    yield sse_event("status", {"phase": "summarizing"})

    items = raw_results
    titles = [(it.get("title") or "").strip() for it in items]
    contents = [(it.get("content") or "").strip() for it in items]
    urls = [(it.get("url") or "").strip() for it in items]

    refs = []
    for i, (t, u) in enumerate(zip(titles or [], urls or []), start=1):
        refs.append({"index": i, "title": t, "url": u})

    streamed_text_parts = []
    for chunk in summarize_text_stream(
        query=extracted.get("query") or query,
        titles=titles,
        contents=contents,
        urls=urls,
        session_context=session_context,
    ):
        streamed_text_parts.append(chunk)
        yield sse_event("delta", {"text": chunk})

    markdown = "".join(streamed_text_parts).strip()

    summarized = {
        **extracted,
        "summary": markdown,
        "summary_json": {
            "answer": [{"type": "markdown", "text": markdown, "citations": []}],
            "references": refs,
        },
    }
    if session_id is not None:
        summarized["session_id"] = session_id
    if email is not None:
        summarized["email"] = email

    return summarized
