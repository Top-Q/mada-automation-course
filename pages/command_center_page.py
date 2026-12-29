from __future__ import annotations

from playwright.sync_api import Locator, Page

from pages.fleet_page import FleetPage
from pages.incident_card import IncidentCard
from pages.intake_dialog import IntakeDialog
from pages.live_map import LiveMap


class CommandCenterPage:
    """
    Description: Mada's main page: the New Call button, the incident queue and the sidebar menu. A UI
        test starts with `CommandCenterPage(page).open()`.
    Aliases: command center, dashboard, main page, home page, operations console
    """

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
        """
        Description: Open the command center in the browser.
        Aliases: open Mada, go to the dashboard, open the main page
        Prerequisite: Mada is running
        Observable: the incident queue, with a card for every call that is not resolved
        """
        self._page.goto(self.URL)
        return self

    def new_call(self) -> IntakeDialog:
        """
        Description: Click New Call, to report a new emergency.
        Aliases: new call, report emergency, open the intake form, create incident
        Prerequisite: the command center is open
        Observable: the Emergency Intake Form dialog
        """
        self._new_call.click()
        return IntakeDialog(self._page)

    def incident(self, title: str) -> IncidentCard:
        """
        Description: Find the card of the call with this title in the queue. It only locates the card and
            clicks nothing.
        Aliases: find call, incident in the queue, call card, emergency card
        Prerequisite: the command center is open, and the title is unique in the queue
        Observable: nothing changes in Mada; the returned card has the locators and actions of the call
        """
        return IncidentCard(self._page, title)

    def live_map(self) -> LiveMap:
        """
        Description: Get the live map, which is next to the incident queue. It clicks nothing.
        Aliases: map, live dispatch map, look at the map
        Prerequisite: the command center is open
        Observable: nothing changes in Mada; the returned map has the markers of ambulances and calls
        """
        return LiveMap(self._page)

    def fleet_status_grid(self) -> FleetPage:
        """
        Description: Click Fleet Status Grid in the sidebar menu.
        Aliases: open the fleet grid, fleet table, ambulance list, fleet status
        Prerequisite: the command center is open
        Observable: the fleet table, with one row per ambulance, replaces the incident queue
        """
        self._fleet_status_grid.click()
        return FleetPage(self._page)
