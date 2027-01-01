"""Retired alternate mock providers; no contact fabrication or delivery."""

from app.services.outreach_policy import blocked_delivery


class MockLeadProvider:
    async def discover_leads(self, query_params, limit):
        return []


class MockEnrichmentProvider:
    async def enrich_lead(self, current_data):
        return {"enrichment_summary": "No verified enrichment available"}


class MockEmailProvider:
    async def send_email(self, recipient, subject, body):
        return blocked_delivery()
