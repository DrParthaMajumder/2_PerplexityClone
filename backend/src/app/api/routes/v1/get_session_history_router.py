from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Query

from src.app.services.tavilySearch.services.get_session_history import get_session_history


router = APIRouter(tags=["session-history"])


@router.get("/session-history")
async def session_history_route(
    session_id: UUID = Query(..., description="The session UUID to fetch history for"),
    limit: int = Query(3, ge=1, le=20, description="Maximum number of summaries to return"),
):
    try:
        result = get_session_history(session_id=session_id, limit=limit)
        return result
    except Exception as e:
        import traceback

        return {
            "status": "error",
            "message": "Unexpected exception during session_history",
            "error": str(e),
            "traceback": traceback.format_exc(),
        }

