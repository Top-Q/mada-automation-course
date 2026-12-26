"""REST driver for Mada. Tests call the API only through this class."""

from __future__ import annotations

from typing import Any

import allure
from playwright.sync_api import APIRequestContext, APIResponse

from drivers.wait import wait_until


class MadaApi:
    """
    Description: Mada's REST API, one method per call. Use it to set up and check state without the UI.
        A test gets it from the `mada` fixture.
    Aliases: API driver, REST API, backend, test setup

    The calls return the raw response and never raise on 4xx or 5xx, so a test can assert
    on a refusal. The `get_...` and `wait_...` methods return the JSON object itself.
    """

    def __init__(self, request: APIRequestContext) -> None:
        self._request: APIRequestContext = request

    def reset(self) -> APIResponse:
        """
        Description: Reset Mada's database to its seed data and clear injected faults. The simulator is not
            reset. The `clean_mada` fixture already calls this before every test.
        Aliases: clean Mada, reset the database, seed data, clean start
        Prerequisite: Mada is running
        Observable: 200; one REPORTED incident and five ambulances, all AVAILABLE except AMB-103, which is
            in MAINTENANCE
        """
        with allure.step("Reset Mada"):
            return self._request.post("/api/qa/reset")

    def create_incident(self, incident: dict[str, Any]) -> APIResponse:
        """
        Description: Create an incident. Mada requires title, priority, lat and lng.
        Aliases: report emergency, new call, intake call, open an incident
        Prerequisite: Mada is running
        Observable: 201 and the new incident, status REPORTED, with no ambulance; 400 and an error when a
            required field is missing, and no incident is created
        """
        with allure.step(f"Create incident '{incident.get('title', '<no title>')}'"):
            return self._request.post("/api/incidents", data=incident)

    def list_incidents(self) -> APIResponse:
        """
        Description: List all incidents, newest first, including the resolved ones.
        Aliases: all calls, incident queue, incident history
        Prerequisite: Mada is running
        Observable: 200 and a list of incidents; nothing changes in Mada
        """
        with allure.step("List incidents"):
            return self._request.get("/api/incidents")

    def get_incident(self, incident_id: int) -> dict[str, Any]:
        """
        Description: Get one incident by its id. It is taken from the list: Mada has no endpoint for a
            single one.
        Aliases: incident status, call details, check a call
        Prerequisite: the incident exists, resolved or not
        Observable: the incident, with its status and ambulanceCode; nothing changes in Mada
        """
        with allure.step(f"Get incident {incident_id}"):
            return self._find("/api/incidents", "id", incident_id)

    def resolve(self, incident_id: int) -> APIResponse:
        """
        Description: Resolve an incident. Mada frees its ambulance and opens a report job.
        Aliases: resolve call, close incident, finish the emergency, release the ambulance
        Prerequisite: the incident is not resolved yet, and its ambulance is ON_SCENE
        Observable: 200, the incident RESOLVED with a resolvedAt time, its ambulance AVAILABLE, and a jobId;
            400 and an error when the incident is already resolved
        """
        with allure.step(f"Resolve incident {incident_id}"):
            return self._request.post(f"/api/incidents/{incident_id}/resolve")

    def list_ambulances(self) -> APIResponse:
        """
        Description: List all ambulances, by code.
        Aliases: the fleet, all ambulances, available ambulances
        Prerequisite: Mada is running
        Observable: 200 and a list of ambulances; nothing changes in Mada
        """
        with allure.step("List ambulances"):
            return self._request.get("/api/ambulances")

    def get_ambulance(self, code: str) -> dict[str, Any]:
        """
        Description: Get one ambulance by its code. It is taken from the list: Mada has no endpoint for a
            single one.
        Aliases: ambulance status, ambulance position, check an ambulance
        Prerequisite: the ambulance exists, for example AMB-101
        Observable: the ambulance, with its status, lat and lng; nothing changes in Mada
        """
        with allure.step(f"Get ambulance {code}"):
            return self._find("/api/ambulances", "code", code)

    def dispatch(self, ambulance_code: str, incident_id: int) -> APIResponse:
        """
        Description: Dispatch an ambulance to an incident. The simulator then drives it there.
        Aliases: send ambulance, assign responder, dispatch call
        Prerequisite: the incident is REPORTED and the ambulance is AVAILABLE
        Observable: 200, both are DISPATCHED, and the incident's ambulanceCode is this ambulance; 400 and an
            error when the ambulance is in MAINTENANCE, and nothing changes
        """
        with allure.step(f"Dispatch {ambulance_code} to incident {incident_id}"):
            return self._request.post(
                "/api/dispatch",
                data={"ambulanceCode": ambulance_code, "incidentId": incident_id},
            )

    def wait_for_ambulance_status(self, code: str, status: str, timeout: float = 15.0) -> dict[str, Any]:
        """
        Description: Wait until the ambulance has this status, and return the ambulance. It raises an
            AssertionError when the timeout, in seconds, passes first.
        Aliases: ambulance arrived, ambulance on scene, wait for arrival
        Prerequisite: something is about to change the status, for example a dispatch before ON_SCENE
        Observable: the returned ambulance has this status
        """
        with allure.step(f"Wait until {code} is {status}"):
            return wait_until(
                lambda: self._find("/api/ambulances", "code", code),
                lambda ambulance: ambulance["status"] == status,
                what=f"{code} to be {status}",
                timeout=timeout,
            )

    def wait_for_position_update(self, code: str, timeout: float = 5.0) -> dict[str, Any]:
        """
        Description: Wait for the simulator's next update of the ambulance, and return the ambulance with its
            real position.
        Aliases: real ambulance position, current location, GPS update
        Prerequisite: the simulator is running
        Observable: the returned ambulance has a new updatedAt time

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
        """
        Description: Wait for the simulator's next update of every ambulance, and return the fleet with the
            real positions.
        Aliases: real fleet positions, where all the ambulances are, GPS update of the fleet
        Prerequisite: the simulator is running
        Observable: every returned ambulance has a new updatedAt time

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
