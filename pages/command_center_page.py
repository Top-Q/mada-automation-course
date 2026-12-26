from __future__ import annotations

from playwright.sync_api import Locator, Page

from pages.incident_card import IncidentCard
from pages.intake_dialog import IntakeDialog


class CommandCenterPage:
    """Mada's main page: the New Call button and the incident queue."""

    URL: str = "http://localhost:3000/"

    def __init__(self, page: Page) -> None:
        self._page: Page = page
        self._new_call: Locator = page.get_by_role("button", name="Create new emergency incident").describe(
            "New Call button"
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
