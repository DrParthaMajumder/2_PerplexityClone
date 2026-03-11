from __future__ import annotations

from typing import Optional
from uuid import UUID, uuid4

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from src.app.services.tavilySearch.agent.controller_streaming import run_pipeline_router_streaming


router = APIRouter(tags=["Langchain-agentic-search-streaming"])


class AgenticSearchStreamingBody(BaseModel):
    query: str
    session_id: Optional[UUID] = None
    email: Optional[str] = None
    verbose: bool = False


@router.post("/agentic-search/stream")
async def agentic_search_stream_route(body: AgenticSearchStreamingBody):
    sid = str(body.session_id or uuid4())
    generator = run_pipeline_router_streaming(
        query=body.query,
        session_id=sid,
        email=body.email,
        verbose=bool(body.verbose),
    )
    return StreamingResponse(
        generator,
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )

