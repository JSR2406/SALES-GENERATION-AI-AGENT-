"""Owner-bound synthetic workflow with single atomic campaign claim."""

from datetime import datetime, timezone
from uuid import uuid4
import logging
from app.core.supabase import supabase
from app.agents.workflow import sales_agent_executor
from app.services.outreach_policy import synthetic_review_gate
from langsmith import tracing_context

logger = logging.getLogger(__name__)


def now():
    return datetime.now(timezone.utc).isoformat()


class AgentService:
    @staticmethod
    async def run_campaign_pipeline(campaign_id: str, owner_id: str):
        # REST conditional UPDATE is a single database mutation; racing/replayed
        # workers cannot claim the same draft. No automatic retry of partial writes.
        claim = (
            supabase.table("campaigns")
            .update({"status": "running", "updated_at": now()})
            .eq("id", campaign_id)
            .eq("user_id", owner_id)
            .eq("status", "draft")
            .eq("sending_mode", "manual_approval")
            .execute()
        )
        if not claim.data:
            return {"status": "not_claimed", "sent": 0}
        state = {
            "campaign_id": campaign_id,
            "campaign_context": claim.data[0],
            "leads": [],
            "status": "started",
            "errors": [],
        }
        try:
            with tracing_context(enabled=False):
                async for events in sales_agent_executor.astream(
                    state, stream_mode="updates"
                ):
                    for node_name, update in events.items():
                        state = {**state, **update}
                        supabase.table("agent_logs").insert(
                            {
                                "id": str(uuid4()),
                                "campaign_id": campaign_id,
                                "node": node_name,
                                "status": "completed",
                                "details": {
                                    "leads_count": len(state.get("leads", [])),
                                    "status": state["status"],
                                    "mode": "dry_run",
                                    "sent": 0,
                                },
                                "created_at": now(),
                            }
                        ).execute()
            if state.get("status") != "dry_run_complete":
                raise RuntimeError("incomplete dry run")
            for lead in state["leads"]:
                allowed, _ = synthetic_review_gate(lead)
                if (
                    not allowed
                    or not lead.get("email_subject")
                    or not lead.get("email_body")
                ):
                    continue
                lead_id = str(uuid4())
                saved = (
                    supabase.table("leads")
                    .insert(
                        {
                            "id": lead_id,
                            "campaign_id": campaign_id,
                            "full_name": lead["full_name"],
                            "company_name": lead["company_name"],
                            "email": lead["email"],
                            "scraped_data_json": lead["scraped_data_json"],
                            "qualification_score": lead["qualification_score"],
                            "qualification_reason": lead["qualification_reason"],
                            "status": "draft_ready",
                            "created_at": now(),
                            "updated_at": now(),
                        }
                    )
                    .execute()
                )
                if not saved.data:
                    raise RuntimeError("fixture insert failed")
                message = (
                    supabase.table("outreach_messages")
                    .insert(
                        {
                            "id": str(uuid4()),
                            "campaign_id": campaign_id,
                            "lead_id": lead_id,
                            "subject": lead["email_subject"],
                            "body": lead["email_body"],
                            "status": "pending_approval",
                            "approved_by_user": False,
                            "created_at": now(),
                            "updated_at": now(),
                        }
                    )
                    .execute()
                )
                if not message.data:
                    raise RuntimeError("draft insert failed")
            final_status = "completed"
        except Exception:
            logger.warning(
                "Synthetic campaign stopped; partial state requires manual review"
            )
            final_status = "failed"
        supabase.table("campaigns").update(
            {"status": final_status, "updated_at": now()}
        ).eq("id", campaign_id).eq("user_id", owner_id).eq(
            "status", "running"
        ).execute()
        return {"status": final_status, "mode": "dry_run", "sent": 0}
