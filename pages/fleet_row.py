from __future__ import annotations

import re

from playwright.sync_api import Locator, Page


class FleetRow:
    """
    Description: One ambulance in the Fleet Status Grid, found by its code (the rows change order).
        `status`, the Current Status cell, is a public locator, so a test can expect the exact status:
        AVAILABLE, DISPATCHED, ON_SCENE or MAINTENANCE.
    Aliases: ambulance row, ambulance status, vehicle status

    `status` matches any known status, so a wrong one fails with the actual text.
    """

    def __init__(self, page: Page, code: str) -> None:
        row: Locator = (
            page.get_by_role("row")
            .filter(has=page.get_by_role("cell", name=code, exact=True))
            .describe(f"fleet row '{code}'")
        )
        self.status: Locator = row.get_by_role(
            "cell", name=re.compile(r"^(AVAILABLE|DISPATCHED|ON_SCENE|MAINTENANCE)$")
        ).describe(f"status of ambulance '{code}'")
