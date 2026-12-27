"""Shared fixtures: the API driver, a clean Mada before every test, and a reported call."""

from __future__ import annotations

import uuid
from collections.abc import Callable, Iterator
from typing import Any

import pytest
from playwright.sync_api import APIRequestContext, APIResponse, Playwright

from config.settings import settings
from drivers.api import MadaApi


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
    An ambulance turns ON_SCENE by itself when it arrives. The call is about a minute's drive
    north of every ambulance, so none can arrive before the test has checked its status.
    """

    def report(title: str, priority: str) -> str:
        unique_title: str = f"{title} {uuid.uuid4().hex[:6]}"
        fleet: list[dict[str, Any]] = mada.wait_for_fleet_update()
        northernmost: dict[str, Any] = max(fleet, key=lambda ambulance: ambulance["lat"])
        created: APIResponse = mada.create_incident(
            {
                "title": unique_title,
                "priority": priority,
                "lat": northernmost["lat"] + 0.02,
                "lng": northernmost["lng"],
            }
        )
        assert created.status == 201, created.text()
        return unique_title

    return report
