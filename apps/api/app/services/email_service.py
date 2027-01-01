"""Outbound delivery is disabled, including mocks and unimplemented providers."""

from typing import Any, Optional
from app.services.outreach_policy import blocked_delivery


class EmailProvider:
    async def send(
        self,
        to_email: str,
        subject: str,
        body: str,
        from_email: str = "agent@venture-demo.invalid",
    ) -> dict[str, Any]:
        return blocked_delivery()


class MockEmailProvider(EmailProvider):
    pass


class ResendEmailProvider(EmailProvider):
    def __init__(self, api_key: str):
        # Intentionally neither retained nor used.
        pass


def get_email_provider(
    provider_name: str = "mock", api_key: Optional[str] = None
) -> EmailProvider:
    return EmailProvider()


email_provider = get_email_provider()
