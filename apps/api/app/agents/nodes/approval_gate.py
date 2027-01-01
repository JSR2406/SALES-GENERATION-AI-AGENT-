"""Retired alternate node cannot enable auto-send."""


async def approval_gate_node(state):
    return {
        "send_decision": False,
        "approval_required": True,
        "next_action": "persist_activity",
        "current_step": "approval_gate",
    }
