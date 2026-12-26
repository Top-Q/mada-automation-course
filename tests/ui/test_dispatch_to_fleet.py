import uuid
from typing import Any

import pytest
from playwright.sync_api import APIResponse, Page, expect

from drivers.api import MadaApi
from pages import CommandCenterPage, DispatchDialog, FleetPage, IncidentCard


@pytest.fixture
def reported_call(mada: MadaApi, clean_mada: None) -> str:
    """The title of a newly reported MEDIUM call, created through the API.

    An ambulance turns ON_SCENE by itself when it arrives. The call is about a minute's drive
    north of every ambulance, so none can arrive before the test has checked the fleet grid.
    """
    title: str = f"Fall at home {uuid.uuid4().hex[:6]}"
    fleet: list[dict[str, Any]] = mada.wait_for_fleet_update()
    northernmost: dict[str, Any] = max(fleet, key=lambda ambulance: ambulance["lat"])
    created: APIResponse = mada.create_incident(
        {
            "title": title,
            "priority": "MEDIUM",
            "description": "Conscious, possible wrist fracture.",
            "lat": northernmost["lat"] + 0.02,
            "lng": northernmost["lng"],
        }
    )
    assert created.status == 201, created.text()
    return title


@pytest.mark.ui
def test_dispatched_ambulance_shows_in_fleet_grid(page: Page, reported_call: str) -> None:
    # Given a clean Mada with a reported call, open in the command center
    command_center: CommandCenterPage = CommandCenterPage(page).open()
    call: IncidentCard = command_center.incident(reported_call)
    expect(call.status).to_have_text("REPORTED")

    # When the dispatcher dispatches the suggested ambulance to it
    dispatch: DispatchDialog = call.dispatch()
    command_center = dispatch.authorize_dispatch()

    # Then the call is dispatched, and its card names the ambulance
    call = command_center.incident(reported_call)
    expect(call.status).to_have_text("DISPATCHED")
    ambulance: str = call.ambulance()

    # And that ambulance is dispatched in the fleet grid
    fleet: FleetPage = command_center.fleet_status_grid()
    expect(fleet.ambulance(ambulance).status).to_have_text("DISPATCHED")
