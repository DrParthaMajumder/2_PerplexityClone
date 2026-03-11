from pydantic import BaseModel
from fastapi import APIRouter
from src.app.services.tavilySearch.pipeline import run_and_save as run_tavily_chain
from pydantic import EmailStr
from uuid import UUID


router = APIRouter(tags=["search"])


class TavilySearchExtractFieldsBody(BaseModel):
    query: str
    user_id: UUID
    email: EmailStr


@router.post("/tavily-search-extract-save-fields")
async def tavily_search_extract_fields_route(body: TavilySearchExtractFieldsBody):
    try:
        data = run_tavily_chain(body.query, str(body.user_id), body.email)
        # Return the normalized extracted fields directly
        return data
    except Exception as e:
        import traceback

        return {
            "status": "error",
            "message": "Unexpected exception during tavily_search_extract_fields",
            "error": str(e),
            "traceback": traceback.format_exc(),
        }
