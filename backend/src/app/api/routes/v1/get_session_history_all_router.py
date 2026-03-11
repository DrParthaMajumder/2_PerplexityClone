
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Query

from src.app.services.tavilySearch.services.get_session_history_all import (
    get_session_history_all,
)


router = APIRouter(tags=["session-history"])


@router.get("/session-history-all")
async def session_history_all_route(
    session_id: UUID = Query(..., description="The session UUID to fetch all results for"),
):
    try:
        return get_session_history_all(session_id=session_id)
    except Exception as e:
        import traceback

        return {
            "status": "error",
            "message": "Unexpected exception during session_history_all",
            "error": str(e),
            "traceback": traceback.format_exc(),
        }

