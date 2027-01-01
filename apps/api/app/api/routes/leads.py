from fastapi import APIRouter, HTTPException, Depends
from app.core.supabase import supabase
from app.api.deps import get_current_user, owned_campaign, campaign_ids
from uuid import UUID

router = APIRouter()


@router.get("")
async def list_leads(
    campaign_id: UUID | None = None, owner: str = Depends(get_current_user)
):
    if campaign_id:
        owned_campaign(supabase, str(campaign_id), owner)
        ids = [str(campaign_id)]
    else:
        ids = campaign_ids(supabase, owner)
    if not ids:
        return []
    return (
        supabase.table("leads")
        .select("*")
        .in_("campaign_id", ids)
        .order("created_at", desc=True)
        .limit(100)
        .execute()
        .data
    )


def _owned_lead(lead_id: UUID, owner: str):
    ids = campaign_ids(supabase, owner)
    rows = (
        supabase.table("leads")
        .select("*")
        .in_("campaign_id", ids)
        .eq("id", str(lead_id))
        .execute()
        .data
        if ids
        else []
    )
    if not rows:
        raise HTTPException(status_code=404, detail="Lead not found")
    return rows[0]


@router.get("/{lead_id}")
async def get_lead(lead_id: UUID, owner: str = Depends(get_current_user)):
    return _owned_lead(lead_id, owner)


@router.delete("/{lead_id}")
async def delete_lead(lead_id: UUID, owner: str = Depends(get_current_user)):
    lead = _owned_lead(lead_id, owner)
    supabase.table("leads").delete().eq("id", str(lead_id)).eq(
        "campaign_id", lead["campaign_id"]
    ).execute()
    return {"status": "success"}
