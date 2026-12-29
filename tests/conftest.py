"""Shared fixtures: the API driver, a clean Mada before every test, and a reported call."""

from __future__ import annotations

import math
import uuid
from collections.abc import Callable, Iterator
from typing import Any

import pytest
from playwright.sync_api import APIRequestContext, APIResponse, Playwright

from config.settings import settings
from drivers.api import MadaApi

# A grid over the area where Mada's intake form places calls (handleCreateIncident in App.tsx)
CALL_LOCATIONS: list[tuple[float, float]] = [
    (32.06 + 0.01 * row, 34.76 + 0.01 * column) for row in range(4) for column in range(5)
]


@pytest.fixture(scope="session")
def api_context(playwright: Playwright) -> Iterator[APIRequestContext]:
    context: APIRequestContext = playwright.request.new_context(base_url=settings.api_url)
    yield context
    context.dispose()


@pytest.fixture
def mada(api_context: APIRequestContext) -> MadaApi:
    return MadaApi(api_context)


@pytest.fixture(autouse=True)
def clean_mada(mada: MadaApi) -> None:
    """Every test starts from a clean Mada. If the reset fails, so does the test."""
    response: APIResponse = mada.reset()
    assert response.status == 200, response.text()


@pytest.fixture
def report_call(mada: MadaApi, clean_mada: None) -> Callable[[str, str], str]:
    """Report a call through the API: `report_call("Fall at home", "MEDIUM")` returns its full title.

    The title gets a unique ending, so a test finds its own call in the queue.
    An ambulance turns ON_SCENE by itself when it arrives. The call is placed as far as possible from
    every ambulance, so none can arrive before the test has checked its status. It stays inside the
    area where Mada's intake form places calls: ambulances stay where they were sent, so a call
    outside it would make the drives of later tests longer.
    """

    def report(title: str, priority: str) -> str:
        unique_title: str = f"{title} {uuid.uuid4().hex[:6]}"
        fleet: list[dict[str, Any]] = mada.wait_for_fleet_update()
        lat, lng = max(
            CALL_LOCATIONS,
            key=lambda place: min(math.dist(place, (ambulance["lat"], ambulance["lng"])) for ambulance in fleet),
        )
        created: APIResponse = mada.create_incident(
            {
                "title": unique_title,
                "priority": priority,
                "lat": lat,
                "lng": lng,
            }
        )
        assert created.status == 201, created.text()
        return unique_title

    return report
