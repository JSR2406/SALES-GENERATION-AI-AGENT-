"""JWT validation and owner-bound access for service-key-backed routes."""

from uuid import UUID
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from app.core.config import settings
from app.core.supabase import supabase

bearer = HTTPBearer(auto_error=False)


def require_configured_secret():
    secret = settings.SECRET_KEY
    if len(secret) < 32 or secret in {
        "CHANGEME_IN_PRODUCTION",
        "generate_a_secure_random_key_here",
    }:
        raise HTTPException(
            status_code=503, detail="Authentication secret not configured"
        )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> str:
    if credentials is None or len(credentials.credentials) > 4096:
        raise HTTPException(status_code=401, detail="Authentication required")
    require_configured_secret()
    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.SECRET_KEY,
            algorithms=["HS256"],
            options={"require_exp": True, "require_sub": True},
        )
        owner = str(UUID(payload["sub"]))
    except (JWTError, ValueError, TypeError, KeyError, AttributeError):
        raise HTTPException(
            status_code=401, detail="Invalid or expired session"
        ) from None
    response = (
        supabase.table("users")
        .select("id")
        .eq("id", owner)
        .eq("is_active", True)
        .execute()
    )
    if not response.data:
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    return owner


def owned_campaign(db, campaign_id: str, owner: str):
    rows = (
        db.table("campaigns")
        .select("*")
        .eq("id", campaign_id)
        .eq("user_id", owner)
        .execute()
        .data
    )
    if not rows:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return rows[0]


def campaign_ids(db, owner: str):
    # Bounded account view. Pagination is a separate release gate.
    rows = (
        db.table("campaigns")
        .select("id")
        .eq("user_id", owner)
        .order("created_at", desc=True)
        .limit(100)
        .execute()
        .data
    )
    return [row["id"] for row in rows]
