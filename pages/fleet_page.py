from __future__ import annotations

from playwright.sync_api import Page

from pages.fleet_row import FleetRow


class FleetPage:
    """The Fleet Status Grid: a table with one row per ambulance."""

    def __init__(self, page: Page) -> None:
        self._page: Page = page

    def ambulance(self, code: str) -> FleetRow:
        """The row of the ambulance with this code."""
        return FleetRow(self._page, code)
