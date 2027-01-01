from fastapi import APIRouter, Depends
from app.core.supabase import supabase
from app.api.deps import get_current_user, campaign_ids

router = APIRouter()


@router.get("/stats")
async def get_dashboard_stats(owner: str = Depends(get_current_user)):
    ids = campaign_ids(supabase, owner)
    leads = pending = sent = 0
    if ids:
        leads = (
            supabase.table("leads")
            .select("id", count="exact")
            .in_("campaign_id", ids)
            .execute()
            .count
            or 0
        )
        pending = (
            supabase.table("outreach_messages")
            .select("id", count="exact")
            .in_("campaign_id", ids)
            .eq("status", "pending_approval")
            .execute()
            .count
            or 0
        )
        # Historical recorded sends, never synthesized by the dry-run workflow.
        sent = (
            supabase.table("outreach_messages")
            .select("id", count="exact")
            .in_("campaign_id", ids)
            .eq("status", "sent")
            .execute()
            .count
            or 0
        )
    stats = [
        {
            "label": label,
            "value": str(value),
            "change": "No trend measured",
            "trend": "neutral",
        }
        for label, value in [
            ("Recorded Leads", leads),
            ("Campaigns", len(ids)),
            ("Pending Approvals", pending),
            ("Historical Sent", sent),
        ]
    ]
    return {
        "stats": stats,
        "recent_activity": [],
        "mode": "dry_run",
        "delivery": "blocked",
    }
