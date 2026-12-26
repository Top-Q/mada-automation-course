from __future__ import annotations

from typing import TYPE_CHECKING, Literal

from playwright.sync_api import Locator, Page

if TYPE_CHECKING:
    from pages.command_center_page import CommandCenterPage

Priority = Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]


class IntakeDialog:
    """
    Description: The 'Emergency Intake Form' dialog, opened by New Call. Fill the fields, then call
        `intake_call` to submit.
    Aliases: intake form, new call form, emergency form, report emergency
    """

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
        """
        Description: Fill the Emergency Title. Mada requires it, and the call is found in the queue by it.
        Aliases: emergency title, call title, name of the incident
        Prerequisite: the intake form is open
        Observable: the title in the Emergency Title field
        """
        self._title.fill(title)

    def priority(self, priority: Priority) -> None:
        """
        Description: Select the Triage Priority: LOW, MEDIUM, HIGH or CRITICAL. A new page starts with HIGH.
        Aliases: triage priority, severity, urgency
        Prerequisite: the intake form is open
        Observable: the priority in the Triage Priority field
        """
        self._priority.select_option(priority)

    def notes(self, notes: str) -> None:
        """
        Description: Fill the Dispatcher Intake Notes. They are optional.
        Aliases: intake notes, call description, incident details
        Prerequisite: the intake form is open
        Observable: the text in the Dispatcher Intake Notes field
        """
        self._notes.fill(notes)

    def intake_call(self) -> CommandCenterPage:
        """
        Description: Click Intake Call, to submit the form and report the call.
        Aliases: submit the call, save the new call, report the emergency
        Prerequisite: the intake form is open and has a title
        Observable: the dialog closes, and the call is in the queue, status REPORTED
        """
        from pages.command_center_page import CommandCenterPage

        self._intake_call.click()
        return CommandCenterPage(self._page)
