"""The action catalog's guard: every public class and method has a docstring."""

import pytest

from tools.build_catalog import build


@pytest.fixture(autouse=True)
def clean_mada() -> None:
    """Replaces the reset in conftest.py: this test reads only the code, so it runs without Mada."""


def test_every_public_action_has_a_docstring() -> None:
    _, missing = build()
    assert not missing, "Missing docstrings:\n" + "\n".join(missing)
