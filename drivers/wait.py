"""The one polling helper of the project."""

from __future__ import annotations

import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")


def wait_until(
    read: Callable[[], T],
    ready: Callable[[T], bool],
    *,
    what: str,
    timeout: float,
    interval: float = 0.25,
) -> T:
    """Call `read` until `ready` accepts its value, and return that value.

    Raises an AssertionError with `what` and the last value when `timeout` seconds pass first.
    """
    deadline: float = time.monotonic() + timeout
    while True:
        value: T = read()
        if ready(value):
            return value
        if time.monotonic() >= deadline:
            raise AssertionError(f"Waited {timeout:g}s for {what}. Last value: {value}")
        time.sleep(interval)
