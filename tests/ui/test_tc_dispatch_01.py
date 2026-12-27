from collections.abc import Callable

import pytest
from playwright.sync_api import Page, expect

from drivers.api import MadaApi
from pages import CommandCenterPage, DispatchDialog, FleetPage, IncidentCard


@pytest.mark.ui
def test_dispatcher_sends_a_different_ambulance(
    page: Page, mada: MadaApi, report_call: Callable[[str, str], str]
) -> None:
    """TC-DISPATCH-01: the dispatcher sends a different ambulance than the suggested one."""
    # Given a MEDIUM call is in the incident queue, with the status REPORTED
    title: str = report_call("Fall from a ladder", "MEDIUM")
    command_center: CommandCenterPage = CommandCenterPage(page).open()
    call: IncidentCard = command_center.incident(title)
    expect(call.status).to_have_text("REPORTED")
    # And at least two ambulances are AVAILABLE
    available: list[str] = [
        ambulance["code"] for ambulance in mada.list_ambulances().json() if ambulance["status"] == "AVAILABLE"
    ]
    assert len(available) >= 2, f"Only {available} are AVAILABLE"

    # When the dispatcher presses Dispatch, and notes which ambulance is suggested
    dialog: DispatchDialog = call.dispatch()
    listed: list[str] = dialog.listed_ambulances()
    suggested: str = dialog.selected_ambulance()

    # Then every ambulance in the list is AVAILABLE
    assert sorted(listed) == sorted(available)

    # When the dispatcher chooses another ambulance and presses Authorize Dispatch
    chosen: str = next(code for code in listed if code != suggested)
    dialog.ambulance(chosen)
    command_center = dialog.authorize_dispatch()

    # Then the dialog closes, and the call has the status DISPATCHED
    expect(dialog.dialog).to_be_hidden()
    call = command_center.incident(title)
    expect(call.status).to_have_text("DISPATCHED")
    # And the call shows the code of the chosen ambulance, not of the suggested one
    assert call.ambulance() == chosen
    # And in the Fleet Status Grid, the suggested ambulance is still AVAILABLE
    fleet: FleetPage = command_center.fleet_status_grid()
    expect(fleet.ambulance(suggested).status).to_have_text("AVAILABLE")
