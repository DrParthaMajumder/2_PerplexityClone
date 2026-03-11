"""Tavily pipeline orchestrator.

Purpose:
- Orchestrates Tavily web search -> validation -> field extraction -> Gemini summarization.
- Provides a class `TavilyPipeline` and a functional wrapper `run_tavily_chain` for ease of use.

Flow:
- tavily_search(query) -> _ensure_ok -> extract_tavily_fields(data) -> summarize_using_gemeni(...)

Notes:
- Keeps steps as plain functions for clarity and lower overhead.
- Summarization uses Gemini and returns Perplexity-style JSON with references.
"""
from src.app.services.tavilySearch.services.tavily_search import tavily_search
from src.app.services.tavilySearch.services.extract_fields import extract_tavily_fields
from src.app.services.tavilySearch.services.summarizer import summarize_using_gemeni


class TavilyPipeline:
    def __init__(self) -> None:
        # No-op init for now; kept for future dependency injection/config.
        pass

    @staticmethod
    def _ensure_ok(res: dict) -> dict:
        if res.get("status") == "ok" and res.get("data") is not None:
            return res["data"]
        raise RuntimeError(res.get("error") or "Unknown Tavily error")

    def _apply_gemini_summary(self, extracted: dict, session_context: str | None) -> dict:
        # Use ALL raw_results' title/content/url when available
        items = (extracted.get("raw_results") or [])
        titles = [(it.get("title") or "").strip() for it in items]
        contents = [(it.get("content") or "").strip() for it in items]
        urls = [(it.get("url") or "").strip() for it in items]
        query = extracted.get("query") or ""
        gen_summary_json = summarize_using_gemeni(query=query, titles=titles, contents=contents, urls=urls, session_context=session_context)
        # Attach JSON summary; keep original extracted fields intact
        return {**extracted, "summary_json": gen_summary_json}

    def run(self, query: str, session_id: str | None = None, email: str | None = None, session_context: str | None = None):
        # 1) Search
        res = tavily_search(query=query)
        # 2) Ensure OK and unwrap data
        data = self._ensure_ok(res)
        # 3) Extract fields
        extracted = extract_tavily_fields(data)
        # 4) Summarize with LLM
        summarized = self._apply_gemini_summary(extracted, session_context)
        # Attach metadata for persistence without sending to LLM
        if session_id is not None:
            summarized["session_id"] = session_id
        if email is not None:
            summarized["email"] = email
        return summarized




# Module-level singleton to preserve existing functional interface
_pipeline = TavilyPipeline()


def run_tavily_chain(query: str, session_id: str | None = None, email: str | None = None, session_context: str | None = None):
    return _pipeline.run(query, session_id=session_id, email=email, session_context=session_context)
