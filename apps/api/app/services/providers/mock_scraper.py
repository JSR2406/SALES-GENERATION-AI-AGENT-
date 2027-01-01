"""Retired mock discovery interface; the active workflow owns synthetic fixtures."""

from app.services.providers.base import BaseLeadScraper


class MockScraperProvider(BaseLeadScraper):
    async def discover_leads(
        self, target_industries, target_titles, target_locations, limit
    ):
        return []
