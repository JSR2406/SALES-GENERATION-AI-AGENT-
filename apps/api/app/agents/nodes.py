"""Retired experimental graph nodes fail closed; use app.agents.workflow."""


async def _retired(state):
    return {"next_action": "end", "send_decision": False, "status": "dry_run_blocked"}


supervisor_node = discover_leads_node = enrich_lead_node = qualify_lead_node = _retired
draft_email_node = approval_gate_node = send_email_node = failure_handler_node = (
    _retired
)
