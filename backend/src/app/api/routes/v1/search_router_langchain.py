from __future__ import annotations

from typing import Optional
from uuid import UUID, uuid4

from fastapi import APIRouter
from pydantic import BaseModel

from src.app.services.tavilySearch.agent.controller import run_pipeline_router


router = APIRouter(tags=["agentic-search"])


class AgenticSearchBody(BaseModel):
    query: str
    session_id: Optional[UUID] = None
    email: Optional[str] = None


@router.post("/agentic-search")
async def agentic_search_route(body: AgenticSearchBody):
    try:
        sid = str(body.session_id or uuid4())
        result = run_pipeline_router(
            query=body.query,
            session_id=sid,
            email=body.email,
        )
        return result
    except Exception as e:
        import traceback

        return {
            "status": "error",
            "message": "Unexpected exception during agentic_search",
            "error": str(e),
            "traceback": traceback.format_exc(),
        }

