from typing import Any

import pytest
from playwright.sync_api import APIResponse

from drivers.api import MadaApi

pytestmark = [pytest.mark.smoke, pytest.mark.api]


@pytest.fixture
def incident_id(mada: MadaApi, clean_mada: None) -> int:
    """A newly reported incident."""
    response: APIResponse = mada.create_incident(
        {
            "title": "Road accident",
            "priority": "HIGH",
            "description": "Two cars, one injured.",
            "lat": 32.0820,
            "lng": 34.7810,
        }
    )
    assert response.status == 201, response.text()
    new_id: int = response.json()["id"]
    return new_id


def test_available_ambulance_is_dispatched(mada: MadaApi, incident_id: int) -> None:
    # When an available ambulance is dispatched to the incident
    response: APIResponse = mada.dispatch("AMB-101", incident_id)

    # Then both are dispatched, and linked. The ambulance is checked only here: from now on
    # the simulator changes its status by itself.
    assert response.status == 200, response.text()
    body: dict[str, Any] = response.json()
    assert body["ambulance"]["status"] == "DISPATCHED"
    assert body["incident"]["status"] == "DISPATCHED"
    assert body["incident"]["ambulanceCode"] == "AMB-101"

    # And the incident list shows it
    listed: dict[str, Any] = mada.get_incident(incident_id)
    assert listed["status"] == "DISPATCHED"
    assert listed["ambulanceCode"] == "AMB-101"


def test_ambulance_in_maintenance_is_refused(mada: MadaApi, incident_id: int) -> None:
    # When an ambulance in maintenance is dispatched to the incident
    response: APIResponse = mada.dispatch("AMB-103", incident_id)

    # Then it is refused
    assert response.status == 400, response.text()
    assert response.json()["error"]

    # And the ambulance and the incident are unchanged
    assert mada.get_ambulance("AMB-103")["status"] == "MAINTENANCE"
    listed: dict[str, Any] = mada.get_incident(incident_id)
    assert listed["status"] == "REPORTED"
    assert listed["ambulanceCode"] is None
