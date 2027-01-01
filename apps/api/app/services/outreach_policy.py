"""No-spend dry-run policy. Never authorizes external delivery."""

from typing import Any

FIXTURE_SOURCE = "synthetic_fixture_v1"
FIXTURE_EMAILS = frozenset(
    {
        "sample-one@venture-demo.invalid",
        "sample-two@venture-demo.invalid",
        "sample-three@venture-demo.invalid",
    }
)


def synthetic_review_gate(lead: dict[str, Any]) -> tuple[bool, str]:
    metadata = lead.get("scraped_data_json")
    if not isinstance(metadata, dict) or metadata.get("source") != FIXTURE_SOURCE:
        return False, "unverified_provenance"
    if not isinstance(lead.get("email"), str) or lead["email"] not in FIXTURE_EMAILS:
        return False, "non_fixture_recipient"
    if metadata.get("opted_out") is not False:
        return False, "suppressed_or_unknown_opt_out"
    if metadata.get("consent") != "not_granted":
        return False, "unexpected_consent_state"
    return True, "synthetic_review_only"


def blocked_delivery() -> dict[str, Any]:
    # No recipient, content, identifiers, or simulated delivery IDs in logs/results.
    return {
        "success": False,
        "provider": "disabled",
        "status": "blocked",
        "delivery_status": "blocked",
        "message_id": None,
        "reason": "outbound_delivery_disabled",
    }
