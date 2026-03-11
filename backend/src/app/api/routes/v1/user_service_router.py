from fastapi import APIRouter
from src.app.services.users.user_service import ClerkUser, save_user


router = APIRouter(tags=["users"])


@router.post("/save-user")
async def save_user_route(user: ClerkUser):
    try:
        result = save_user(user)
        if result.get("error") is None:
            status = result.get("status")
            if status == "updated":
                message = "User updated successfully"
            elif status == "inserted":
                message = "User inserted successfully"
            else:
                message = "User processed successfully"
            return {"status": status, "message": message, "data": result.get("data")}
        return {
            "status": "error",
            "message": "User save encountered an issue",
            "error": result.get("error"),
            "data": None,
        }
    except Exception as e:
        import traceback

        # Never propagate as 500; return structured error with status
        return {
            "status": "error",
            "message": "Unexpected exception during user save",
            "error": str(e),
            "traceback": traceback.format_exc(),
        }
