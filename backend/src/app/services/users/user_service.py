"""
User service.

Purpose:
- Persist user records in the Supabase `users` table.

Key components:
- `ClerkUser`: input schema for user details.
- `save_user`: upsert-by-email (case-insensitive) without mutating `id`.

Behavior:
- Normalizes email, composes display name, updates existing by stored email; otherwise inserts.
- Includes provided UUID if present; otherwise lets the database generate it.
- Returns: {"status": "updated"|"inserted"|"error", "data": Any, "error": str|None}.
"""

from pydantic import BaseModel
from uuid import UUID
from src.app.utils.supabase_client import get_supabase


class ClerkUser(BaseModel):
    id: UUID | None = None  # UUID if provided; optional. DB can generate.
    email: str
    first_name: str = ""
    last_name: str = ""
    image_url: str = ""


def save_user(user: ClerkUser) -> dict:
    supabase = get_supabase()
    name = f"{user.first_name} {user.last_name}".strip()
    # Normalize email for consistent storage and lookup
    email_norm = user.email.strip().lower()
    # Base payload (do not include id by default; DB manages UUID)
    user_data = {
        "email": email_norm,
        "name": name,
        "image_url": user.image_url,
    }
    try:
        # 1) Check if exists by email (case-insensitive) and update by email only
        existing = (
            supabase.table("users")
            .select("email")
            .ilike("email", email_norm)
            .maybe_single()
            .execute()
        )
        exists = bool(getattr(existing, "data", None))

        if exists:
            # Update by the exact stored email value to avoid case issues (never touch id)
            existing_email = (
                existing.data.get("email")
                if isinstance(existing.data, dict)
                else user.email
            )
            resp = (
                supabase.table("users")
                .update(user_data)
                .eq("email", existing_email)
                .execute()
            )
            return {
                "status": "updated",
                "data": getattr(resp, "data", None),
                "error": None,
            }
        else:
            # 3) Insert new. If a UUID is provided, use it; otherwise let DB default
            insert_payload = dict(user_data)
            if user.id is not None:
                insert_payload["id"] = str(user.id)
            resp = supabase.table("users").insert(insert_payload).execute()
            return {
                "status": "inserted",
                "data": getattr(resp, "data", None),
                "error": None,
            }
    except Exception as e:
        return {"status": "error", "data": None, "error": str(e)}
