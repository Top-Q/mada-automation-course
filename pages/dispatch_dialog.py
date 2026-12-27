from __future__ import annotations

import re
from typing import TYPE_CHECKING

from playwright.sync_api import Locator, Page

if TYPE_CHECKING:
    from pages.command_center_page import CommandCenterPage


class DispatchDialog:
    """
    Description: The 'Select Response Asset' dialog, opened by the Dispatch button of a call. It has one
        public locator to check: `dialog`, the whole dialog, which is hidden once it closes.
    Aliases: dispatch dialog, select ambulance, choose responder, response asset
    """

    def __init__(self, page: Page) -> None:
        self._page: Page = page
        self.dialog: Locator = page.get_by_role("dialog", name="Select Response Asset").describe(
            "Select Response Asset dialog"
        )
        self._ambulance: Locator = self.dialog.get_by_label("Available Emergency Units").describe(
            "Available Emergency Units select"
        )
        self._listed_ambulances: Locator = (
            self._ambulance.get_by_role("option").filter(has_text=re.compile(r"AMB-\d+")).describe("listed ambulances")
        )
        self._authorize_dispatch: Locator = self.dialog.get_by_role("button", name="Authorize Dispatch").describe(
            "Authorize Dispatch button"
        )

    def listed_ambulances(self) -> list[str]:
        """
        Description: Read the codes of all the ambulances in the list, for example AMB-101.
        Aliases: ambulances in the list, available ambulances, which ambulances can be sent
        Prerequisite: the dialog is open
        Observable: nothing changes in Mada; the codes are returned, or an empty list when none is available
        """
        return [text.split()[0] for text in self._listed_ambulances.all_inner_texts()]

    def selected_ambulance(self) -> str:
        """
        Description: Read the code of the ambulance that is selected now. Right after the dialog opens, it is
            the one that Mada suggests.
        Aliases: suggested ambulance, default ambulance, which ambulance is suggested
        Prerequisite: the dialog is open
        Observable: nothing changes in Mada; the code is returned, or an empty text when none is selected
        """
        return self._ambulance.input_value()

    def ambulance(self, code: str) -> None:
        """
        Description: Choose the ambulance with this code from the list. It is sent only when the dialog is
            confirmed.
        Aliases: choose another ambulance, select ambulance, change the suggested ambulance
        Prerequisite: the dialog is open, and the ambulance is in the list
        Observable: the ambulance is selected in the Available Emergency Units field
        """
        self._ambulance.select_option(code)

    def authorize_dispatch(self) -> CommandCenterPage:
        """
        Description: Click Authorize Dispatch, to send the selected ambulance: the one that Mada suggested,
            unless another was chosen.
        Aliases: confirm dispatch, authorize dispatch, send the ambulance
        Prerequisite: the dialog is open and an ambulance is selected, so at least one is AVAILABLE
        Observable: the dialog closes, and the card of the call shows DISPATCHED and the ambulance's code
        """
        from pages.command_center_page import CommandCenterPage

        self._authorize_dispatch.click()
        return CommandCenterPage(self._page)
