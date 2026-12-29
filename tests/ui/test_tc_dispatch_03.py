import math
import uuid

import pytest
from playwright.sync_api import Page, expect

from drivers.api import MadaApi
from drivers.wait import wait_until
from pages import CommandCenterPage, IncidentCard, IntakeDialog, LiveMap, MapMarker

# Mada chooses the location of the call. The longest drive in its area takes about two and a half minutes.
ARRIVAL_TIMEOUT_S: float = 180
# Less than two seconds of driving
MOVED_PX: float = 3
REACHED_PX: float = 2


def distance(ambulance: MapMarker, call: MapMarker) -> float:
    """How far apart the two markers are, in pixels. Infinite while the map is redrawing one of them."""
    start: tuple[float, float] | None = ambulance.position()
    end: tuple[float, float] | None = call.position()
    return math.dist(start, end) if start and end else math.inf


@pytest.mark.ui
def test_dispatched_ambulance_drives_to_the_call(page: Page, mada: MadaApi) -> None:
    """TC-DISPATCH-03: a dispatched ambulance drives to the call and arrives."""
    # Given the dashboard is open, with the ambulances where they really are: right after a reset,
    # Mada shows them at their bases for a moment
    mada.wait_for_fleet_update()
    command_center: CommandCenterPage = CommandCenterPage(page).open()

    # When the dispatcher reports a new call
    title: str = f"Chest pain at the bus stop {uuid.uuid4().hex[:6]}"
    intake: IntakeDialog = command_center.new_call()
    intake.title(title)
    intake.priority("HIGH")
    command_center = intake.intake_call()

    # Then the new call is on the map
    live_map: LiveMap = command_center.live_map()
    call_marker: MapMarker = live_map.call(title)
    expect(call_marker.marker).to_be_visible()

    # When the dispatcher dispatches the suggested ambulance to it
    command_center = command_center.incident(title).dispatch().authorize_dispatch()

    # Then the call has the status DISPATCHED, and so has the ambulance's marker
    call: IncidentCard = command_center.incident(title)
    expect(call.status).to_have_text("DISPATCHED")
    code: str = call.ambulance()
    ambulance_marker: MapMarker = live_map.ambulance(code)
    expect(ambulance_marker.marker).to_have_accessible_name(f"Ambulance {code} status DISPATCHED")

    # And the ambulance's marker moves towards the call
    start: float = wait_until(
        lambda: distance(ambulance_marker, call_marker), math.isfinite, what="both markers on the map", timeout=5
    )
    wait_until(
        lambda: distance(ambulance_marker, call_marker),
        lambda now: now < start - MOVED_PX,
        what=f"{code} to come closer to the call than {start:.0f} pixels",
        timeout=15,
    )

    # And the marker reaches the call, and shows ON_SCENE
    expect(ambulance_marker.marker).to_have_accessible_name(
        f"Ambulance {code} status ON_SCENE", timeout=ARRIVAL_TIMEOUT_S * 1000
    )
    wait_until(
        lambda: distance(ambulance_marker, call_marker),
        lambda now: now <= REACHED_PX,
        what=f"{code} to be at the call on the map",
        timeout=5,
    )
