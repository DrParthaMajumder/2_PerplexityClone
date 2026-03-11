"""Fetch recent summarized Tavily search results for a given session.

 - Purpose: Query Supabase for latest `summary_json` entries tied to `session_id`.
 - Inputs: `session_id` (str|UUID), `limit` (int, default 3).
 - Returns: {"exists": bool, "summaries": List[dict]} where `summaries` contains
   up to `limit` most recent non-null summaries.
 """
from typing import List, Union
import re
from uuid import UUID

from src.app.utils.supabase_client import get_supabase

def get_session_history(session_id: Union[str, UUID], limit: int = 5) -> dict:
    """
    Return session history info for a given session_id.

    Response shape:
      {
        "exists": bool,                 # whether any rows exist for this session
        "summaries": List[dict]         # up to `limit` latest non-null summary_json entries
      }
    """
    sid = str(session_id)
    client = get_supabase()
    # enforce maximum top 5; if fewer exist, Supabase will return whatever is available
    limit = max(1, min(int(limit or 5), 5))
    resp = (
        client.table("tavily_search_results_summarized")
        .select("query, summary, created_at")
        .eq("session_id", sid)
        .order("created_at", desc=True)
        .limit(limit)
        .execute()
    )

    rows = getattr(resp, "data", None) or []
    summaries: List[dict] = []
    for r in rows:
        if not isinstance(r, dict):
            continue
        q = (r.get("query") or "")
        s = (r.get("summary") or "")
        # remove numeric bracketed citations like [1], [2, 3]
        s = re.sub(r"\[\s*\d+(?:\s*,\s*\d+)*\s*\]", "", s)
        # remove newlines and collapse excessive whitespace
        q = re.sub(r"\s+", " ", q).strip()
        s = re.sub(r"\s+", " ", s).strip()
        if q or s:
            summaries.append({"user": q, "aiResponse": s})
    return {"exists": len(rows) > 0, "previous_conversations": summaries}


if __name__ == "__main__":
    import json
    test_session_id = "3fa85f64-5717-4562-b3fc-2c963f66afa6"
    print(f"Testing get_session_history with session_id: {test_session_id}")
    result = get_session_history(test_session_id, limit=3)
    print(json.dumps(result, indent=2))
