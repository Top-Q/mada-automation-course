import uuid
from dataclasses import dataclass
from typing import Any

import pytest
from playwright.sync_api import APIResponse, Page, expect

from drivers.api import MadaApi
from pages import CommandCenterPage, DispatchDialog, FleetPage, IncidentCard

ARRIVAL_TIMEOUT_MS: float = 90_000


@dataclass(frozen=True)
class ReportedCall:
    title: str
    nearby_ambulance: str


@pytest.fixture
def reported_call(mada: MadaApi, clean_mada: None) -> ReportedCall:
    """A newly reported MEDIUM call, created through the API, and an available ambulance near it.

    A reset does not move the ambulances, so the call is placed by the real position of one of them:
    about 30 seconds of driving away. That is far enough to see it DISPATCHED before it arrives.
    """
    title: str = f"Fall at home {uuid.uuid4().hex[:6]}"
    fleet: list[dict[str, Any]] = mada.wait_for_fleet_update()
    nearby: dict[str, Any] = next(item for item in fleet if item["status"] == "AVAILABLE")
    created: APIResponse = mada.create_incident(
        {
            "title": title,
            "priority": "MEDIUM",
            "description": "Conscious, possible wrist fracture.",
            "lat": nearby["lat"] + 0.01,
            "lng": nearby["lng"],
        }
    )
    assert created.status == 201, created.text()
    return ReportedCall(title, nearby["code"])


@pytest.mark.ui
def test_dispatched_ambulance_arrives_at_the_call(page: Page, reported_call: ReportedCall) -> None:
    # Given a clean Mada with a reported call, open in the command center
    command_center: CommandCenterPage = CommandCenterPage(page).open()
    call: IncidentCard = command_center.incident(reported_call.title)
    expect(call.status).to_have_text("REPORTED")

    # When the dispatcher dispatches the ambulance near it
    dispatch: DispatchDialog = call.dispatch()
    dispatch.ambulance(reported_call.nearby_ambulance)
    command_center = dispatch.authorize_dispatch()

    # Then the call is dispatched, and its card names the ambulance
    call = command_center.incident(reported_call.title)
    expect(call.status).to_have_text("DISPATCHED")
    ambulance: str = call.ambulance()

    # And that ambulance is on its way in the fleet grid
    fleet: FleetPage = command_center.fleet_status_grid()
    expect(fleet.ambulance(ambulance).status).to_have_text("DISPATCHED")

    # And it arrives
    expect(fleet.ambulance(ambulance).status).to_have_text("ON_SCENE", timeout=ARRIVAL_TIMEOUT_MS)
