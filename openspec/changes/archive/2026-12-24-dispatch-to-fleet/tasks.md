# Tasks

Load the `page-objects` skill before writing code in `pages/` or `tests/ui/`. Mada must be running for tasks 1.1, 3.1 and 4.

## 1. Setup through the API

- [x] 1.1 Add `wait_for_fleet_update` to `MadaApi` in `drivers/api/mada_api.py`. Verify that the driver still serves the gate: `uv run pytest tests/api -v`

## 2. Page objects

- [x] 2.1 Add `FleetRow` and `FleetPage`, and export them from `pages/__init__.py`. Verify: `uv run --with mypy mypy --strict pages`
- [x] 2.2 Add `fleet_status_grid()` to `CommandCenterPage`, and `status` and `ambulance()` to `IncidentCard`. Verify: `uv run --with mypy mypy --strict pages`

## 3. Test

- [x] 3.1 Add `tests/ui/test_dispatch_to_fleet.py`, marked `ui`, for the scenario "Reported incident is dispatched in the dashboard", with the `reported_call` fixture from design decision 2. Verify: `uv run pytest tests/ui/test_dispatch_to_fleet.py -v`

## 4. Whole suite

- [x] 4.1 Run the new test twice in a row, with no reset by hand in between. Verify: `uv run pytest tests/ui/test_dispatch_to_fleet.py; uv run pytest tests/ui/test_dispatch_to_fleet.py`
- [x] 4.2 Check the code against the skill's "Before you finish" list, and run the whole suite. Verify: `uv run pytest`
