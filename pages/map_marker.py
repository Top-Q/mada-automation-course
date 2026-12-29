from __future__ import annotations

from playwright.sync_api import FloatRect, Locator


class MapMarker:
    """
    Description: One marker on the live map: an ambulance or an open call. It has one public locator to
        check: `marker`. The accessible name of an ambulance's marker holds its status, for example
        `Ambulance AMB-101 status DISPATCHED`.
    Aliases: marker, ambulance on the map, call on the map, position on the map
    """

    def __init__(self, marker: Locator) -> None:
        self.marker: Locator = marker

    def position(self) -> tuple[float, float] | None:
        """
        Description: Read where the center of the marker is now, as x and y in pixels.
        Aliases: where is the ambulance, marker position, location on the map
        Prerequisite: the marker is on the map
        Observable: nothing changes in Mada; the position is returned, or None when the map is just
            redrawing the marker, so read it again
        """
        box: FloatRect | None = self.marker.bounding_box()
        if box is None:
            return None
        return box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
