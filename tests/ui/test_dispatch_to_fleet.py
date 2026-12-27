from collections.abc import Callable

import pytest
from playwright.sync_api import Page, expect

from pages import CommandCenterPage, DispatchDialog, FleetPage, IncidentCard


@pytest.mark.ui
def test_dispatched_ambulance_shows_in_fleet_grid(page: Page, report_call: Callable[[str, str], str]) -> None:
    # Given a clean Mada with a reported call, open in the command center
    title: str = report_call("Fall at home", "MEDIUM")
    command_center: CommandCenterPage = CommandCenterPage(page).open()
    call: IncidentCard = command_center.incident(title)
    expect(call.status).to_have_text("REPORTED")

    # When the dispatcher dispatches the suggested ambulance to it
    dispatch: DispatchDialog = call.dispatch()
    command_center = dispatch.authorize_dispatch()

    # Then the call is dispatched, and its card names the ambulance
    call = command_center.incident(title)
    expect(call.status).to_have_text("DISPATCHED")
    ambulance: str = call.ambulance()

    # And that ambulance is dispatched in the fleet grid
    fleet: FleetPage = command_center.fleet_status_grid()
    expect(fleet.ambulance(ambulance).status).to_have_text("DISPATCHED")
