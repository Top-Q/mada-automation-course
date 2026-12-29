from __future__ import annotations

from playwright.sync_api import Locator, Page

from pages.map_marker import MapMarker


class LiveMap:
    """
    Description: The live map of the command center, with a marker for every ambulance and every open call.
    Aliases: map, live dispatch map, ambulances on the map, follow an ambulance
    """

    def __init__(self, page: Page) -> None:
        self._map: Locator = page.get_by_test_id("live-leaflet-map").describe("live map")

    def ambulance(self, code: str) -> MapMarker:
        """
        Description: Find the marker of the ambulance with this code. It only locates the marker and clicks
            nothing.
        Aliases: ambulance on the map, ambulance marker, follow the ambulance
        Prerequisite: the map is visible
        Observable: nothing changes in Mada; the returned marker has the ambulance's status and position
        """
        return MapMarker(self._map.get_by_test_id(f"marker-vehicle-{code}").describe(f"map marker of '{code}'"))

    def call(self, title: str) -> MapMarker:
        """
        Description: Find the marker of the open call with this title. It only locates the marker and clicks
            nothing.
        Aliases: call on the map, incident marker, incident alert, where is the call
        Prerequisite: the map is visible, and the title is unique among the open calls
        Observable: nothing changes in Mada; the returned marker has the position of the call
        """
        # By label and not by role: Leaflet's wrapper is a button with the same name.
        return MapMarker(
            self._map.get_by_label(f"Incident Alert: {title}", exact=True).describe(f"map marker of call '{title}'")
        )
