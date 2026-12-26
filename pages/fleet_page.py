from __future__ import annotations

from playwright.sync_api import Page

from pages.fleet_row import FleetRow


class FleetPage:
    """
    Description: The Fleet Status Grid: a table with one row per ambulance.
    Aliases: fleet grid, fleet table, ambulance list, active fleet
    """

    def __init__(self, page: Page) -> None:
        self._page: Page = page

    def ambulance(self, code: str) -> FleetRow:
        """
        Description: Find the row of the ambulance with this code. It only locates the row and clicks nothing.
        Aliases: find ambulance, ambulance row, vehicle in the fleet
        Prerequisite: the Fleet Status Grid is open
        Observable: nothing changes in Mada; the returned row has the ambulance's status
        """
        return FleetRow(self._page, code)
