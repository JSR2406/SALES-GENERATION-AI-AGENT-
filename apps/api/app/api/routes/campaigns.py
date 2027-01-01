"""Authenticated draft-only campaign and review routes."""

from datetime import datetime, timezone
from typing import Annotated, Literal
from uuid import UUID, uuid4
from fastapi import APIRouter, BackgroundTasks, HTTPException, Depends
from pydantic import BaseModel, ConfigDict, Field, AliasChoices, StringConstraints
from app.core.supabase import supabase
from app.api.deps import get_current_user, owned_campaign, campaign_ids
from app.services.agent_service import AgentService
from app.services.outreach_policy import synthetic_review_gate

router = APIRouter()
ShortText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)
]


class DryRunCampaign(BaseModel):
    model_config = ConfigDict(extra="forbid")
    campaign_name: ShortText = Field(
        validation_alias=AliasChoices("campaign_name", "name")
    )
    target_industries: list[ShortText] = Field(default_factory=list, max_length=10)
    target_locations: list[ShortText] = Field(default_factory=list, max_length=10)
    target_job_titles: list[ShortText] = Field(default_factory=list, max_length=10)
    target_company_size: ShortText | None = Field(
        default=None,
        validation_alias=AliasChoices("target_company_size", "company_size"),
    )
    offer_summary: str = Field(default="", max_length=1500)
    value_proposition: str = Field(default="", max_length=1500)
    max_leads: int = Field(default=3, ge=1, le=100)
    sending_mode: Literal["manual_approval"] = "manual_approval"


@router.post("")
async def create_campaign(
    campaign_data: DryRunCampaign,
    background_tasks: BackgroundTasks,
    owner: str = Depends(get_current_user),
):
    now = datetime.now(timezone.utc).isoformat()
    payload = {
        **campaign_data.model_dump(),
        "id": str(uuid4()),
        "user_id": owner,
        "status": "draft",
        "created_at": now,
        "updated_at": now,
    }
    response = supabase.table("campaigns").insert(payload).execute()
    if not response.data:
        raise HTTPException(status_code=400, detail="Failed to create campaign")
    campaign = response.data[0]
    background_tasks.add_task(AgentService.run_campaign_pipeline, campaign["id"], owner)
    return {"status": "success", "campaign": campaign, "mode": "dry_run", "sent": 0}


@router.get("")
async def list_campaigns(owner: str = Depends(get_current_user)):
    return (
        supabase.table("campaigns")
        .select("*")
        .eq("user_id", owner)
        .order("created_at", desc=True)
        .limit(100)
        .execute()
        .data
    )


def _approvals(ids):
    if not ids:
        return []
    rows = (
        supabase.table("outreach_messages")
        .select("*, leads(*)")
        .in_("campaign_id", ids)
        .eq("status", "pending_approval")
        .limit(100)
        .execute()
        .data
    )
    return [
        {
            **row,
            "lead_name": row["leads"]["full_name"],
            "company": row["leads"]["company_name"],
            "score": row["leads"]["qualification_score"],
            "delivery": "blocked",
            "mode": "dry_run",
        }
        for row in rows
        if isinstance(row.get("leads"), dict)
        and row["leads"].get("campaign_id") == row.get("campaign_id")
        and synthetic_review_gate(row["leads"])[0]
    ]


@router.get("/approvals")
async def all_pending_approvals(owner: str = Depends(get_current_user)):
    return _approvals(campaign_ids(supabase, owner))


@router.get("/{campaign_id}")
async def get_campaign(campaign_id: UUID, owner: str = Depends(get_current_user)):
    return owned_campaign(supabase, str(campaign_id), owner)


@router.get("/{campaign_id}/approvals")
async def get_pending_approvals(
    campaign_id: UUID, owner: str = Depends(get_current_user)
):
    owned_campaign(supabase, str(campaign_id), owner)
    return _approvals([str(campaign_id)])


def _review(message_id: UUID, owner: str, decision: str):
    ids = campaign_ids(supabase, owner)
    if not ids:
        raise HTTPException(status_code=404, detail="Draft not found")
    rows = (
        supabase.table("outreach_messages")
        .select("*")
        .in_("campaign_id", ids)
        .eq("id", str(message_id))
        .execute()
        .data
    )
    if not rows:
        raise HTTPException(status_code=404, detail="Draft not found")
    row = rows[0]
    owned_campaign(supabase, row["campaign_id"], owner)
    leads = (
        supabase.table("leads")
        .select("*")
        .eq("id", row["lead_id"])
        .eq("campaign_id", row["campaign_id"])
        .execute()
        .data
    )
    if not leads or not synthetic_review_gate(leads[0])[0]:
        raise HTTPException(
            status_code=409,
            detail="Draft evidence is not eligible for synthetic review",
        )
    if row["status"] == decision:
        return {"status": "success", "replayed": True, "delivery": "blocked"}
    if row["status"] != "pending_approval":
        raise HTTPException(status_code=409, detail="Draft already resolved")
    updated = (
        supabase.table("outreach_messages")
        .update(
            {
                "status": decision,
                "approved_by_user": decision == "approved",
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }
        )
        .eq("id", str(message_id))
        .eq("campaign_id", row["campaign_id"])
        .eq("status", "pending_approval")
        .execute()
    )
    if not updated.data:
        raise HTTPException(status_code=409, detail="Draft review changed; refresh")
    return {
        "status": "success",
        "data": updated.data,
        "delivery": "blocked",
        "mode": "dry_run",
    }


@router.post("/approve/{message_id}")
@router.post("/approvals/{message_id}/approve")
async def approve_message(message_id: UUID, owner: str = Depends(get_current_user)):
    return _review(message_id, owner, "approved")


@router.post("/approvals/{message_id}/reject")
async def reject_message(message_id: UUID, owner: str = Depends(get_current_user)):
    return _review(message_id, owner, "rejected")
