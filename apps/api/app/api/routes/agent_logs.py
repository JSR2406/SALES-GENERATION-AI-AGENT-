from uuid import UUID
from fastapi import APIRouter, Depends
from app.core.supabase import supabase
from app.api.deps import get_current_user, owned_campaign

router = APIRouter()


@router.get("/{campaign_id}")
async def get_agent_logs(campaign_id: UUID, owner: str = Depends(get_current_user)):
    owned_campaign(supabase, str(campaign_id), owner)
    rows = (
        supabase.table("agent_logs")
        .select("*")
        .eq("campaign_id", str(campaign_id))
        .order("created_at")
        .limit(100)
        .execute()
        .data
    )
    return {"logs": rows}
