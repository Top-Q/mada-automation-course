from __future__ import annotations

from typing import TYPE_CHECKING

from playwright.sync_api import Locator, Page

if TYPE_CHECKING:
    from pages.command_center_page import CommandCenterPage


class DispatchDialog:
    """The 'Select Response Asset' dialog opened by an incident's Dispatch button."""

    def __init__(self, page: Page) -> None:
        self._page: Page = page
        dialog: Locator = page.get_by_role("dialog", name="Select Response Asset").describe(
            "Select Response Asset dialog"
        )
        self._ambulance: Locator = dialog.get_by_label("Available Emergency Units").describe(
            "Available Emergency Units select"
        )
        self._authorize_dispatch: Locator = dialog.get_by_role("button", name="Authorize Dispatch").describe(
            "Authorize Dispatch button"
        )

    def ambulance(self, code: str) -> None:
        """Choose the ambulance with this code. It is sent only when the dialog is confirmed."""
        self._ambulance.select_option(code)

    def authorize_dispatch(self) -> CommandCenterPage:
        """Click Authorize Dispatch to send the selected ambulance. The dialog closes and the command center is back."""
        from pages.command_center_page import CommandCenterPage

        self._authorize_dispatch.click()
        return CommandCenterPage(self._page)
