"""REST driver for Mada. Tests call the API only through this class."""

from __future__ import annotations

from typing import Any

import allure
from playwright.sync_api import APIRequestContext, APIResponse

from drivers.wait import wait_until


class MadaApi:
    """Mada's REST API, one method per call.

    The calls return the raw response and never raise on 4xx or 5xx, so a test can assert
    on a refusal. The `get_...` and `wait_...` methods return the JSON object itself.
    """

    def __init__(self, request: APIRequestContext) -> None:
        self._request: APIRequestContext = request

    def reset(self) -> APIResponse:
        """Reset Mada's database to its seed data and clear injected faults. The simulator is not reset."""
        with allure.step("Reset Mada"):
            return self._request.post("/api/qa/reset")

    def create_incident(self, incident: dict[str, Any]) -> APIResponse:
        """Create an incident. Mada requires title, priority, lat and lng."""
        with allure.step(f"Create incident '{incident.get('title', '<no title>')}'"):
            return self._request.post("/api/incidents", data=incident)

    def list_incidents(self) -> APIResponse:
        """List all incidents, newest first."""
        with allure.step("List incidents"):
            return self._request.get("/api/incidents")

    def get_incident(self, incident_id: int) -> dict[str, Any]:
        """One incident, taken from the list: Mada has no endpoint for a single one."""
        with allure.step(f"Get incident {incident_id}"):
            return self._find("/api/incidents", "id", incident_id)

    def resolve(self, incident_id: int) -> APIResponse:
        """Resolve an incident. Mada frees its ambulance and opens a report job."""
        with allure.step(f"Resolve incident {incident_id}"):
            return self._request.post(f"/api/incidents/{incident_id}/resolve")

    def list_ambulances(self) -> APIResponse:
        """List all ambulances, by code."""
        with allure.step("List ambulances"):
            return self._request.get("/api/ambulances")

    def get_ambulance(self, code: str) -> dict[str, Any]:
        """One ambulance, taken from the list: Mada has no endpoint for a single one."""
        with allure.step(f"Get ambulance {code}"):
            return self._find("/api/ambulances", "code", code)

    def dispatch(self, ambulance_code: str, incident_id: int) -> APIResponse:
        """Dispatch an ambulance to an incident. The simulator then drives it there."""
        with allure.step(f"Dispatch {ambulance_code} to incident {incident_id}"):
            return self._request.post(
                "/api/dispatch",
                data={"ambulanceCode": ambulance_code, "incidentId": incident_id},
            )

    def wait_for_ambulance_status(self, code: str, status: str, timeout: float = 15.0) -> dict[str, Any]:
        """Wait until the ambulance has this status, and return the ambulance."""
        with allure.step(f"Wait until {code} is {status}"):
            return wait_until(
                lambda: self._find("/api/ambulances", "code", code),
                lambda ambulance: ambulance["status"] == status,
                what=f"{code} to be {status}",
                timeout=timeout,
            )

    def wait_for_position_update(self, code: str, timeout: float = 5.0) -> dict[str, Any]:
        """Wait for the simulator's next update of the ambulance, and return the ambulance.

        Right after a reset Mada shows the seeded position, not where the ambulance really is.
        """
        with allure.step(f"Wait for a position update of {code}"):
            before: str = self._find("/api/ambulances", "code", code)["updatedAt"]
            return wait_until(
                lambda: self._find("/api/ambulances", "code", code),
                lambda ambulance: ambulance["updatedAt"] != before,
                what=f"a position update of {code}",
                timeout=timeout,
            )

    def wait_for_fleet_update(self, timeout: float = 5.0) -> list[dict[str, Any]]:
        """Wait for the simulator's next update of every ambulance, and return the fleet.

        The same as `wait_for_position_update`, for a test that needs all the real positions.
        """
        with allure.step("Wait for a position update of the whole fleet"):
            before: dict[str, str] = {item["code"]: item["updatedAt"] for item in self._list("/api/ambulances")}
            return wait_until(
                lambda: self._list("/api/ambulances"),
                lambda fleet: all(item["updatedAt"] != before[item["code"]] for item in fleet),
                what="a position update of every ambulance",
                timeout=timeout,
            )

    def _find(self, path: str, key: str, value: str | int) -> dict[str, Any]:
        for item in self._list(path):
            if item[key] == value:
                return item
        raise AssertionError(f"GET {path} has no item with {key} {value}")

    def _list(self, path: str) -> list[dict[str, Any]]:
        response: APIResponse = self._request.get(path)
        assert response.ok, f"GET {path} returned {response.status}: {response.text()}"
        items: list[dict[str, Any]] = response.json()
        return items
