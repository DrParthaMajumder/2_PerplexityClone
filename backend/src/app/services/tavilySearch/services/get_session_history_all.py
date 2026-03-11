
"""Fetch all Tavily summarized search results for a given session.

Purpose:
  - Query Supabase for *all* rows tied to a `session_id` in
    `tavily_search_results_summarized`.

Inputs:
  - session_id: str|UUID

Returns:
  {
    "exists": bool,
    "results": List[dict]
  }
"""

from __future__ import annotations

from typing import Any, Dict, List, Union
from uuid import UUID

from src.app.utils.supabase_client import get_supabase


def get_session_history_all(session_id: Union[str, UUID]) -> Dict[str, Any]:
    """Return all stored results for a given session_id."""

    sid = str(session_id)
    client = get_supabase()

    resp = (
        client.table("tavily_search_results_summarized")
        .select(
            "request_id, session_id, query, summary, summary_json, images, raw_results, follow_up_questions, used_search, response_time, created_at"
        )
        .eq("session_id", sid)
        .order("created_at", desc=True)
        .execute()
    )

    rows: List[Dict[str, Any]] = getattr(resp, "data", None) or []
    rows = [r for r in rows if isinstance(r, dict)]
    return {"exists": len(rows) > 0, "results": rows}

