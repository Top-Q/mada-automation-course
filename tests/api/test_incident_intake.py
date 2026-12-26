from typing import Any

import pytest
from playwright.sync_api import APIResponse

from drivers.api import MadaApi

pytestmark = [pytest.mark.smoke, pytest.mark.api]

COMPLETE_INCIDENT: dict[str, Any] = {
    "title": "Structure fire",
    "priority": "CRITICAL",
    "description": "Smoke on the third floor.",
    "lat": 32.0800,
    "lng": 34.7800,
}


def test_complete_incident_is_reported(mada: MadaApi) -> None:
    # When a complete incident is created
    response: APIResponse = mada.create_incident(COMPLETE_INCIDENT)

    # Then it is reported, with no ambulance
    assert response.status == 201, response.text()
    incident: dict[str, Any] = response.json()
    assert incident["status"] == "REPORTED"
    assert incident["title"] == COMPLETE_INCIDENT["title"]
    assert incident["priority"] == COMPLETE_INCIDENT["priority"]
    assert incident["ambulanceCode"] is None

    # And it is in the incident list
    assert mada.get_incident(incident["id"])["status"] == "REPORTED"


@pytest.mark.parametrize("missing", ["title", "priority", "lat", "lng"])
def test_incomplete_incident_is_refused(mada: MadaApi, missing: str) -> None:
    # Given the incidents Mada has now
    before: list[dict[str, Any]] = mada.list_incidents().json()

    # When an incident without a required field is created
    incomplete: dict[str, Any] = {key: value for key, value in COMPLETE_INCIDENT.items() if key != missing}
    response: APIResponse = mada.create_incident(incomplete)

    # Then it is refused
    assert response.status == 400, response.text()
    assert response.json()["error"]

    # And no incident was created
    assert mada.list_incidents().json() == before
