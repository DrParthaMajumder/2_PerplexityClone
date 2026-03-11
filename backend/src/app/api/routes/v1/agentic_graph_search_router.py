from __future__ import annotations

from typing import Optional
from uuid import UUID, uuid4

from fastapi import APIRouter
from pydantic import BaseModel

from src.app.services.tavilySearchLanggraph.agentic_graph_search import run_agentic_graph
from src.app.services.tavilySearch.services.get_session_history import get_session_history


router = APIRouter(tags=["agentic-graph-search"])


class AgenticGraphSearchBody(BaseModel):
    query: str
    session_id: Optional[UUID] = None
    email: Optional[str] = None


@router.post("/agentic-graph-search")
async def agentic_graph_search_route(body: AgenticGraphSearchBody):
    try:
        sid = str(body.session_id or uuid4())
        # Build compact session_context server-side (mirrors controller behavior)
        session_context: Optional[str] = None
        try:
            hist = get_session_history(session_id=sid, limit=5)
            pcs = hist.get("previous_conversations") or hist.get("summaries") or []
            if pcs:
                lines = []
                for item in pcs:
                    if isinstance(item, dict):
                        u = str(item.get("user") or "").strip()
                        a = str(item.get("aiResponse") or "").strip()
                        if u or a:
                            lines.append(f"- User: {u}\n  Assistant: {a}")
                if lines:
                    ctx = "\n".join(lines)
                    if len(ctx) > 2000:
                        ctx = ctx[:2000]
                    session_context = ctx
        except Exception:
            session_context = None
        result = run_agentic_graph(
            query=body.query,
            session_id=sid,
            email=body.email,
            session_context=session_context,
        )
        return result
    except Exception as e:
        import traceback

        return {
            "status": "error",
            "message": "Unexpected exception during agentic_graph_search",
            "error": str(e),
            "traceback": traceback.format_exc(),
        }
