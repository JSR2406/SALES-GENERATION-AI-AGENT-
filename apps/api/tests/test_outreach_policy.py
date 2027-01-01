from copy import deepcopy
import asyncio
import pytest
from app.services.outreach_policy import synthetic_review_gate, FIXTURE_SOURCE
from app.services.email_service import (
    get_email_provider,
    MockEmailProvider,
    ResendEmailProvider,
)
from app.services.providers.mock_email import MockEmailProvider as LegacyMock
from app.services.providers.mocks import MockEmailProvider as OlderMock

BASE = {
    "email": "sample-one@venture-demo.invalid",
    "scraped_data_json": {
        "source": FIXTURE_SOURCE,
        "consent": "not_granted",
        "opted_out": False,
    },
}


@pytest.mark.parametrize(
    "field,value,allowed",
    [
        ("source", FIXTURE_SOURCE, True),
        ("source", "llm_generated", False),
        ("source", None, False),
        ("opted_out", True, False),
        ("opted_out", None, False),
        ("opted_out", "false", False),
        ("consent", "approved", False),
        ("consent", None, False),
        ("email", "contact@example.com", False),
    ],
)
def test_policy_cases(field, value, allowed):
    item = deepcopy(BASE)
    if field == "email":
        item[field] = value
    else:
        item["scraped_data_json"][field] = value
    assert synthetic_review_gate(item)[0] is allowed


def test_all_email_adapters_fail_closed():
    async def run():
        for provider in [
            get_email_provider("resend", "fake"),
            get_email_provider("unknown"),
            MockEmailProvider(),
            ResendEmailProvider("fake"),
        ]:
            result = await provider.send("not-fixture@example.com", "subject", "body")
            assert (
                result["success"] is False
                and result["status"] == "blocked"
                and result["message_id"] is None
            )
        for provider in [LegacyMock(), OlderMock()]:
            result = await provider.send_email(
                "not-fixture@example.com", "subject", "body"
            )
            assert result["delivery_status"] == "blocked"

    asyncio.run(run())
