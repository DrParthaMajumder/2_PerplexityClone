from typing import Literal
from pydantic import BaseModel
from fastapi import APIRouter
from src.app.services.tavilySearch.services.tavily_search import tavily_search


router = APIRouter(tags=["search"])


class TavilySearchBody(BaseModel):
    query: str
    max_results: int = 5
    search_depth: Literal["basic", "advanced"] = "advanced"
    include_answer: bool = True


@router.post("/tavily-search")
async def tavily_search_route(body: TavilySearchBody):
    try:
        result = tavily_search(
            query=body.query,
            max_results=body.max_results,
            search_depth=body.search_depth,
            include_answer=body.include_answer,
        )
        return result
    except Exception as e:
        import traceback

        return {
            "status": "error",
            "message": "Unexpected exception during tavily_search",
            "error": str(e),
            "traceback": traceback.format_exc(),
        }
