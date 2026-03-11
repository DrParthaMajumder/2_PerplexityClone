"""Return a de-duplicated list of recent sessions for a user.

Option A (Perplexity-style): one row per session_id.

We store one DB row per request, so multiple rows can share the same session_id.
This function returns the most recent row per session_id, ordered by recency.

Args:
    email: User email to scope results.
    limit: Max number of unique sessions to return.

Returns:
    {
      "results": [
         {"session_id": str, "request_id": str|None, "query": str, "created_at": str|None},
         ...
      ]
    }
"""

from __future__ import annotations

from typing import Any, Dict, List

from src.app.utils.supabase_client import get_supabase


def get_library_recent(email: str, limit: int = 20) -> Dict[str, Any]:
    email_norm = (email or "").strip().lower()
    if not email_norm:
        return {"results": []}

    limit = max(1, min(int(limit or 20), 100))

    client = get_supabase()

    # Over-fetch so we can de-duplicate by session_id while still returning `limit` sessions.
    fetch_limit = min(max(limit * 5, limit), 500)

    resp = (
        client.table("tavily_search_results_summarized")
        .select("session_id, request_id, query, created_at")
        .ilike("email", email_norm)
        .order("created_at", desc=True)
        .limit(fetch_limit)
        .execute()
    )

    rows: List[Dict[str, Any]] = getattr(resp, "data", None) or []
    rows = [r for r in rows if isinstance(r, dict)]

    # Step 1: determine which sessions are the most recently active
    # (based on latest created_at per session).
    ordered_session_ids: List[str] = []
    last_activity_by_session: Dict[str, Any] = {}
    seen_sessions: set[str] = set()

    for r in rows:
        session_id = r.get("session_id")
        if not isinstance(session_id, str) or not session_id:
            continue
        if session_id in seen_sessions:
            continue

        seen_sessions.add(session_id)
        ordered_session_ids.append(session_id)
        last_activity_by_session[session_id] = r.get("created_at")

        if len(ordered_session_ids) >= limit:
            break

    if not ordered_session_ids:
        return {"results": []}

    # Step 2: fetch the earliest row for each of those sessions so the title (query)
    # is stable (initial query of the session).
    first_resp = (
        client.table("tavily_search_results_summarized")
        .select("session_id, request_id, query, created_at")
        .ilike("email", email_norm)
        .in_("session_id", ordered_session_ids)
        .order("created_at", desc=False)
        .execute()
    )

    first_rows: List[Dict[str, Any]] = getattr(first_resp, "data", None) or []
    first_rows = [r for r in first_rows if isinstance(r, dict)]

    first_by_session: Dict[str, Dict[str, Any]] = {}
    for r in first_rows:
        session_id = r.get("session_id")
        if not isinstance(session_id, str) or not session_id:
            continue
        if session_id in first_by_session:
            continue
        first_by_session[session_id] = r

    results: List[Dict[str, Any]] = []
    for session_id in ordered_session_ids:
        first = first_by_session.get(session_id) or {}
        results.append(
            {
                "session_id": session_id,
                "request_id": first.get("request_id"),
                "query": first.get("query") or "",
                # Keep ordering/recency based on last activity.
                "created_at": last_activity_by_session.get(session_id),
            }
        )

    return {"results": results}
