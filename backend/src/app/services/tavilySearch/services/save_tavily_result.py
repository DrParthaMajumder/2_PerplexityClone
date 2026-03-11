"""
Save Tavily Pipeline Result to Supabase

This module provides a single utility function `save_tavily_result` that persists
the output of the Tavily search pipeline into the `tavily_search_results_summarized`
table in Supabase. It handles optional fields, normalizes response times, and
supports both insert and upsert operations based on the presence of `request_id`.

Author: Your Team
Purpose: Centralized persistence layer for Tavily search results.
Dependencies:
  - Supabase client (src.app.utils.supabase_client.get_supabase)
  - Python typing utilities
"""

from typing import Any, Dict
from src.app.utils.supabase_client import get_supabase


def save_tavily_result(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Persist a Tavily pipeline result into Supabase.

    Expected payload keys (subset):
      - request_id: str | None
      - query: str
      - email: str | None
      - session_id: str | None
      - summary: str | None
      - images: list
      - raw_results: list
      - response_time: int|float|str|None
      - follow_up_questions: list|dict|None
      - summary_json: dict (Perplexity-style structured answer)

    Table: tavily_search_results_summarized
      - Upsert on request_id when provided, otherwise insert.

    Returns:
      - dict with keys: status ("ok"|"error"), data, error
    """
    try:
        # Initialize Supabase client for database operations
        client = get_supabase()

        # Extract required and optional fields from the payload
        request_id = payload.get("request_id")
        query = payload.get("query")

        # Normalize response_time to integer milliseconds; ignore invalid values
        response_time_val = payload.get("response_time")
        try:
            if response_time_val is not None:
                response_time_val = int(float(response_time_val))
        except Exception:
            response_time_val = None

        # Prepare the document for insertion/upsertion
        data_to_store: Dict[str, Any] = {
            "request_id": request_id,
            "query": query,
            "email": payload.get("email"),
            "session_id": payload.get("session_id"),
            "summary": payload.get("summary"),
            "images": payload.get("images", []),
            "raw_results": payload.get("raw_results", []),
            "response_time": response_time_val,
            "follow_up_questions": payload.get("follow_up_questions"),
            "summary_json": payload.get("summary_json"),
            "used_search": payload.get("used_search"),
        }

        # Target table for storing search results
        table = client.table("tavily_search_results_summarized")

        # Perform upsert if request_id exists, otherwise insert a new row
        if request_id:
            resp = table.upsert(data_to_store, on_conflict="request_id").execute()
        else:
            resp = table.insert(data_to_store).execute()

        # Return success response with Supabase data
        return {
            "status": "ok",
            "data": getattr(resp, "data", None),
            "error": None,
        }
    except Exception as e:
        # Return error response with exception message
        return {
            "status": "error",
            "data": None,
            "error": str(e),
        }
