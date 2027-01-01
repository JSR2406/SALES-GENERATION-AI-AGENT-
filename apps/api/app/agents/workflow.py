"""Bounded LangGraph dry-run: generate fictional fixtures, qualify, draft, stop."""

from typing import Any, TypedDict
from langgraph.graph import StateGraph, END
from app.services.outreach_policy import FIXTURE_SOURCE, synthetic_review_gate


class AgentState(TypedDict):
    campaign_id: str
    campaign_context: dict[str, Any]
    leads: list[dict[str, Any]]
    status: str
    errors: list[str]


async def prospect_node(state: AgentState):
    context = state["campaign_context"]
    industries = context.get("target_industries") or ["Unspecified"]
    limit = context.get("max_leads", 3)
    if type(limit) is not int:
        limit = 3
    limit = min(max(limit, 0), 3)
    rows = [
        (
            "Sample Prospect One",
            "Sample Company One",
            "sample-one@venture-demo.invalid",
            False,
        ),
        (
            "Sample Prospect Two",
            "Sample Company Two",
            "sample-two@venture-demo.invalid",
            True,
        ),
        (
            "Sample Prospect Three",
            "Sample Company Three",
            "sample-three@venture-demo.invalid",
            False,
        ),
    ]
    return {
        "leads": [
            {
                "full_name": name,
                "company_name": company,
                "email": email,
                "industry": industries[0],
                "scraped_data_json": {
                    "source": FIXTURE_SOURCE,
                    "consent": "not_granted",
                    "opted_out": suppressed,
                    "synthetic": True,
                },
            }
            for name, company, email, suppressed in rows[:limit]
        ],
        "status": "synthetic_prospecting_complete",
    }


async def qualify_node(state: AgentState):
    result = []
    for lead in state["leads"]:
        allowed, reason = synthetic_review_gate(lead)
        result.append(
            {
                **lead,
                "qualification_score": 8.0 if allowed else 0.0,
                "qualification_reason": (
                    "Synthetic ICP fixture; not verified lead" if allowed else reason
                ),
            }
        )
    return {"leads": result, "status": "synthetic_qualification_complete"}


async def draft_node(state: AgentState):
    result = []
    offer = str(state["campaign_context"].get("offer_summary") or "No offer supplied")[
        :1500
    ]
    for lead in state["leads"]:
        allowed, reason = synthetic_review_gate(lead)
        row = {**lead, "email_subject": None, "email_body": None}
        if allowed and lead.get("qualification_score", 0) >= 7:
            row.update(
                {
                    "email_subject": "DRY RUN: sample outreach draft",
                    "email_body": "Fictional prospect preview. No contact was collected and no email will be sent.\n\n"
                    "Unverified campaign-supplied offer: " + offer,
                }
            )
        else:
            row["review_reason"] = reason
        result.append(row)
    return {"leads": result, "status": "synthetic_drafting_complete"}


async def send_node(state: AgentState):
    """Compatibility node name; irrevocably stop before any provider invocation."""
    return {
        "leads": [
            {**lead, "send_status": "blocked", "send_message_id": None}
            for lead in state["leads"]
        ],
        "status": "dry_run_complete",
        "errors": state.get("errors", []),
    }


def create_workflow():
    workflow = StateGraph(AgentState)
    for name, node in (
        ("prospect", prospect_node),
        ("qualify", qualify_node),
        ("draft", draft_node),
        ("send_gate", send_node),
    ):
        workflow.add_node(name, node)
    workflow.set_entry_point("prospect")
    workflow.add_edge("prospect", "qualify")
    workflow.add_edge("qualify", "draft")
    workflow.add_edge("draft", "send_gate")
    workflow.add_edge("send_gate", END)
    return workflow.compile()


sales_agent_executor = create_workflow()
