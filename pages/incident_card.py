from __future__ import annotations

from playwright.sync_api import Locator, Page

from pages.dispatch_dialog import DispatchDialog


class IncidentCard:
    """One incident in the queue, found by its title (its test id contains the incident id).

    `card` is public so a test can expect it to show a status, or to disappear after Resolve.
    """

    def __init__(self, page: Page, title: str) -> None:
        self._page: Page = page
        self.card: Locator = page.get_by_role("status").filter(has_text=title).describe(
            f"incident card '{title}'"
        )
        self._dispatch: Locator = self.card.get_by_role("button", name="Dispatch").describe(
            f"Dispatch button of '{title}'"
        )
        self._resolve: Locator = self.card.get_by_role("button", name="Resolve").describe(
            f"Resolve button of '{title}'"
        )

    def dispatch(self) -> DispatchDialog:
        """Click Dispatch. Opens the dispatch dialog."""
        self._dispatch.click()
        return DispatchDialog(self._page)

    def resolve(self) -> None:
        self._resolve.click()
