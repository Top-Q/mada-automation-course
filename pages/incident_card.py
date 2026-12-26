from __future__ import annotations

import re

from playwright.sync_api import Locator, Page

from pages.dispatch_dialog import DispatchDialog


class IncidentCard:
    """
    Description: One incident in the queue, found by its title (its test id contains the incident id).
        It has two public locators to check: `card`, the whole card, which is hidden once the call
        is resolved, and `status`, the exact status: REPORTED or DISPATCHED.
    Aliases: call card, incident card, call in the queue, emergency

    `status` matches any known status, so a wrong one fails with the actual text.
    """

    def __init__(self, page: Page, title: str) -> None:
        self._page: Page = page
        self.card: Locator = page.get_by_role("status").filter(has_text=title).describe(
            f"incident card '{title}'"
        )
        self.status: Locator = self.card.get_by_text(
            re.compile(r"^(REPORTED|DISPATCHED|RESOLVED)$")
        ).describe(f"status of '{title}'")
        self._ambulance: Locator = self.card.get_by_text(re.compile(r"^AMB-\d+$")).describe(
            f"ambulance assigned to '{title}'"
        )
        self._dispatch: Locator = self.card.get_by_role("button", name="Dispatch").describe(
            f"Dispatch button of '{title}'"
        )
        self._resolve: Locator = self.card.get_by_role("button", name="Resolve").describe(
            f"Resolve button of '{title}'"
        )

    def ambulance(self) -> str:
        """
        Description: Read the code of the ambulance assigned to the call, for example AMB-101.
        Aliases: assigned ambulance, which ambulance, assigned responder
        Prerequisite: the call is in the queue, status DISPATCHED
        Observable: nothing changes in Mada; the code is returned as text
        """
        return self._ambulance.inner_text().strip()

    def dispatch(self) -> DispatchDialog:
        """
        Description: Click Dispatch, to choose an ambulance for the call. The ambulance is sent only when
            the dialog is confirmed.
        Aliases: dispatch call, send ambulance, assign responder
        Prerequisite: the call is in the queue, status REPORTED
        Observable: the Select Response Asset dialog, with the first available ambulance selected
        """
        self._dispatch.click()
        return DispatchDialog(self._page)

    def resolve(self) -> None:
        """
        Description: Click Resolve, to close the call.
        Aliases: resolve call, close incident, finish the emergency, release the ambulance
        Prerequisite: the call is in the queue, status DISPATCHED
        Observable: the call leaves the queue, so `card` is hidden
        """
        self._resolve.click()
