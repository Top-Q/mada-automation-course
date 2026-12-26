# Tasks

Mada must be running for every command from task 1.3 on.

## 1. Driver and fixtures (used by every requirement)

- [x] 1.1 Add `config/settings.py` with `api_url` (environment variable `MADA_API_URL`, default `http://localhost:3001`) and `drivers/wait.py` with `wait_until`. Verify: `uv run python -c "from config.settings import settings; from drivers.wait import wait_until; print(settings.api_url)"`
- [x] 1.2 Add `drivers/api/mada_api.py` with `MadaApi`: `reset`, `create_incident`, `list_incidents`, `get_incident`, `resolve`, `list_ambulances`, `get_ambulance`, `dispatch`, `wait_for_ambulance_status` and `wait_for_position_update`. Verify: `uv run python -c "from drivers.api import MadaApi"`
- [x] 1.3 Add the markers `smoke` and `api` to `pytest.ini`, and `tests/conftest.py` with the fixtures `api_context`, `mada` and the autouse `clean_mada`. Verify that the UI test still passes with it: `uv run pytest tests/ui -v`

## 2. Intake

- [x] 2.1 Add `tests/api/test_incident_intake.py` for "A complete incident is accepted" and "An incomplete incident is refused" (one case per required field). Verify: `uv run pytest tests/api/test_incident_intake.py -v`

## 3. Dispatch

- [x] 3.1 Add `tests/api/test_dispatch.py` for "An available ambulance is dispatched to an incident" and "An ambulance in maintenance is not dispatched". Verify: `uv run pytest tests/api/test_dispatch.py -v`

## 4. Resolve

- [x] 4.1 Add `tests/api/test_resolve.py` for "An incident is resolved exactly once", following design decision 7. Verify: `uv run pytest tests/api/test_resolve.py -v`

## 5. Release gate

- [x] 5.1 Run the gate twice in a row, to show that no test depends on what an earlier one left behind. Verify: `uv run pytest -m smoke; uv run pytest -m smoke`
