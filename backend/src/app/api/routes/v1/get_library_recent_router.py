from __future__ import annotations

from fastapi import APIRouter, Query

from src.app.services.tavilySearch.services.get_library_recent import get_library_recent


router = APIRouter(tags=["library"])


@router.get("/library/recent")
async def library_recent_route(
    email: str = Query(..., description="User email to scope recent library items"),
    limit: int = Query(20, ge=1, le=100, description="Max number of unique sessions"),
):
    try:
        return get_library_recent(email=email, limit=limit)
    except Exception as e:
        import traceback

        return {
            "status": "error",
            "message": "Unexpected exception during library_recent",
            "error": str(e),
            "traceback": traceback.format_exc(),
        }
