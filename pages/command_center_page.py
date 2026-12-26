from __future__ import annotations

from playwright.sync_api import Locator, Page

from pages.fleet_page import FleetPage
from pages.incident_card import IncidentCard
from pages.intake_dialog import IntakeDialog


class CommandCenterPage:
    """Mada's main page: the New Call button, the incident queue and the sidebar menu."""

    URL: str = "http://localhost:3000/"

    def __init__(self, page: Page) -> None:
        self._page: Page = page
        self._new_call: Locator = page.get_by_role("button", name="Create new emergency incident").describe(
            "New Call button"
        )
        self._fleet_status_grid: Locator = page.get_by_role("button", name="Fleet Status Grid").describe(
            "Fleet Status Grid menu item"
        )

    def open(self) -> CommandCenterPage:
        self._page.goto(self.URL)
        return self

    def new_call(self) -> IntakeDialog:
        """Click New Call. Opens the intake dialog."""
        self._new_call.click()
        return IntakeDialog(self._page)

    def incident(self, title: str) -> IncidentCard:
        """The card of the incident with this title in the queue."""
        return IncidentCard(self._page, title)

    def fleet_status_grid(self) -> FleetPage:
        """Click Fleet Status Grid in the menu. The fleet grid replaces the queue."""
        self._fleet_status_grid.click()
        return FleetPage(self._page)
