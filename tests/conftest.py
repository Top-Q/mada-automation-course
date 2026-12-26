"""Shared fixtures: the API driver, and a clean Mada before every test."""

from __future__ import annotations

from collections.abc import Iterator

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
