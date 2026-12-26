from __future__ import annotations

from typing import TYPE_CHECKING

from playwright.sync_api import Locator, Page

if TYPE_CHECKING:
    from pages.command_center_page import CommandCenterPage


class DispatchDialog:
    """
    Description: The 'Select Response Asset' dialog, opened by the Dispatch button of a call.
    Aliases: dispatch dialog, select ambulance, choose responder, response asset
    """

    def __init__(self, page: Page) -> None:
        self._page: Page = page
        dialog: Locator = page.get_by_role("dialog", name="Select Response Asset").describe(
            "Select Response Asset dialog"
        )
        self._authorize_dispatch: Locator = dialog.get_by_role("button", name="Authorize Dispatch").describe(
            "Authorize Dispatch button"
        )

    def authorize_dispatch(self) -> CommandCenterPage:
        """
        Description: Click Authorize Dispatch, to send the ambulance that Mada suggested.
        Aliases: confirm dispatch, authorize dispatch, send the suggested ambulance
        Prerequisite: the dialog is open and suggests an ambulance, so at least one is AVAILABLE
        Observable: the dialog closes, and the card of the call shows DISPATCHED and the ambulance's code
        """
        from pages.command_center_page import CommandCenterPage

        self._authorize_dispatch.click()
        return CommandCenterPage(self._page)
