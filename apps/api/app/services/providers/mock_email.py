from app.services.providers.base import BaseEmailProvider
from app.services.outreach_policy import blocked_delivery


class MockEmailProvider(BaseEmailProvider):
    async def send_email(self, recipient_email: str, subject: str, body: str):
        return blocked_delivery()
