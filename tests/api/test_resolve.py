from typing import Any

import pytest
from playwright.sync_api import APIResponse

from drivers.api import MadaApi

pytestmark = [pytest.mark.smoke, pytest.mark.api]


@pytest.fixture
def on_scene_incident_id(mada: MadaApi, clean_mada: None) -> int:
    """An incident with AMB-101 on scene.

    A reset does not reset the simulator, so AMB-101 is wherever earlier tests left it. The
    incident is created at its real position, and the ambulance arrives within seconds.
    """
    ambulance: dict[str, Any] = mada.wait_for_position_update("AMB-101")
    created: APIResponse = mada.create_incident(
        {
            "title": "Collapsed pedestrian",
            "priority": "HIGH",
            "description": "Unconscious adult on the pavement.",
            "lat": ambulance["lat"],
            "lng": ambulance["lng"],
        }
    )
    assert created.status == 201, created.text()
    new_id: int = created.json()["id"]

    dispatched: APIResponse = mada.dispatch("AMB-101", new_id)
    assert dispatched.status == 200, dispatched.text()
    mada.wait_for_ambulance_status("AMB-101", "ON_SCENE")
    return new_id


def test_on_scene_incident_is_resolved(mada: MadaApi, on_scene_incident_id: int) -> None:
    # When the incident is resolved
    response: APIResponse = mada.resolve(on_scene_incident_id)

    # Then it is resolved, its ambulance is free, and a report job is open
    assert response.status == 200, response.text()
    body: dict[str, Any] = response.json()
    assert body["incident"]["status"] == "RESOLVED"
    assert body["incident"]["resolvedAt"]
    assert body["ambulance"]["code"] == "AMB-101"
    assert body["ambulance"]["status"] == "AVAILABLE"
    assert body["jobId"]


def test_second_resolve_is_refused(mada: MadaApi, on_scene_incident_id: int) -> None:
    # Given the incident is already resolved
    first: APIResponse = mada.resolve(on_scene_incident_id)
    assert first.status == 200, first.text()

    # When it is resolved again
    second: APIResponse = mada.resolve(on_scene_incident_id)

    # Then it is refused
    assert second.status == 400, second.text()
    assert second.json()["error"]

    # And the incident is still resolved
    assert mada.get_incident(on_scene_incident_id)["status"] == "RESOLVED"
