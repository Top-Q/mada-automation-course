from __future__ import annotations

from typing import TYPE_CHECKING, Literal

from playwright.sync_api import Locator, Page

if TYPE_CHECKING:
    from pages.command_center_page import CommandCenterPage

Priority = Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]


class IntakeDialog:
    """The 'Emergency Intake Form' dialog opened by New Call."""

    def __init__(self, page: Page) -> None:
        self._page: Page = page
        dialog: Locator = page.get_by_role("dialog", name="Emergency Intake Form").describe(
            "Emergency Intake Form dialog"
        )
        self._title: Locator = dialog.get_by_label("Emergency Title").describe("Emergency Title field")
        self._priority: Locator = dialog.get_by_label("Triage Priority").describe("Triage Priority select")
        self._notes: Locator = dialog.get_by_label("Dispatcher Intake Notes").describe(
            "Dispatcher Intake Notes field"
        )
        self._intake_call: Locator = dialog.get_by_role("button", name="Intake Call").describe(
            "Intake Call button"
        )

    def title(self, title: str) -> None:
        self._title.fill(title)

    def priority(self, priority: Priority) -> None:
        self._priority.select_option(priority)

    def notes(self, notes: str) -> None:
        self._notes.fill(notes)

    def intake_call(self) -> CommandCenterPage:
        """Click Intake Call. The dialog closes and the command center is back."""
        from pages.command_center_page import CommandCenterPage

        self._intake_call.click()
        return CommandCenterPage(self._page)
