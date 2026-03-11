from fastapi import APIRouter, HTTPException
from src.app.services.searchSession.user_session import (
    SearchCreate,
    save_search,
)


router = APIRouter(tags=["searches"])


@router.post("/save-search")
async def save_search_route(payload: SearchCreate):
    try:
        result = save_search(payload)
        if result["status"] == "error":
            raise HTTPException(
                status_code=500,
                detail={
                    "message": "Failed to save search",
                    "error": result["error"]
                }
            )
        return result
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        raise HTTPException(
            status_code=500,
            detail={
                "message": "Unexpected exception during save_search",
                "error": str(e),
                "traceback": traceback.format_exc(),
            }
        )
