# Proposal

## Why

Release managers need a clear yes or no on whether Mada can ship, and nothing gives one today. An emergency call moves through intake, dispatch and resolve. Checking those steps and their refusals through the REST API is fast and stable, so it is the first release gate.

## What Changes

- Add an API driver in `drivers/api/` for Mada's incident, dispatch, resolve, ambulance and reset endpoints, with one named `allure.step` per call. UI tests can use it later for setup.
- Add `tests/conftest.py` with an autouse fixture that resets Mada before every test.
- Add tests in `tests/api/`, marked `smoke` and `api`, for:
  - intake accepted, and refused when a required field is missing;
  - dispatch accepted, and refused for an ambulance in maintenance;
  - resolve accepted, and refused the second time.
- `uv run pytest -m smoke` becomes the release-gate command.

## Out of Scope

- UI and map tests, and any change to `pages/` or `tests/ui/`.
- The incident report after resolve, system logs, and live updates.
- Outages through `/api/qa/mock-error`.
- Other refusals: unknown ambulance or incident, and missing dispatch fields.
- Changing Mada, or checking its database and queues directly.

## Capabilities

### New Capabilities

- `incident-lifecycle`: what Mada does with an incident from intake through dispatch to resolve, and what it refuses.

### Modified Capabilities

None.

## Impact

- New: `drivers/`, `config/settings.py`, `tests/conftest.py`, `tests/api/`, and the markers `smoke` and `api` in `pytest.ini`.
- The autouse reset also runs before the existing UI test, which already resets Mada itself. A second reset does no harm.
- No new dependencies. Mada must be running.
