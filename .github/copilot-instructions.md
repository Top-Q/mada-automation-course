# Mada automation

Test automation for **Mada**, an emergency dispatch command center: calls come in as incidents,
ambulances are dispatched to them, and incidents are resolved. Python, pytest, Playwright and
Allure, managed with uv.

## Mada, the system under test

- Its source is in `..\mada`, next to this repo. Read it, never edit it.
- Start it with `docker compose up --build` in `..\mada`. The UI is on http://localhost:3000 and
  the REST API on http://localhost:3001.
- The API's endpoints are in `..\mada\backend\src\server.ts`. The simulator that drives the
  ambulances is `..\mada\simulator\src\simulator.ts`.

## Where things are

- `pages/`: page objects, one class per page, dialog or repeated part
- `tests/ui/`: browser tests, marked `ui`
- `catalog/`: every action the page objects and the API driver offer, built by
  `tools/build_catalog.py`. Never edit it by hand.
- `.github/skills/`: how the team does specific tasks (page objects, OpenSpec, playwright-cli)
- `openspec/`: the specs, and the changes to them
- `vault/`: what Mada should do, as linked notes from the PRD, and the manual test cases. Write there
  only as the knowledge-vault skill describes.
- `pytest.ini`: browser options, markers (`--strict-markers` is on), Allure results

## Commands

```powershell
uv sync                                  # install the locked dependencies
uv run pytest                            # all tests
uv run pytest tests/ui -v                # one folder
allure generate --clean allure-results   # build the report
allure open                              # open it
```

## Team conventions

- Every test starts from a clean Mada: an autouse fixture in tests/conftest.py calls POST /api/qa/reset.
- HTTP only through Playwright's APIRequestContext. No requests, no httpx.
- UI tests go through the page objects in pages/, as the page-objects skill describes.
- One allure.step per call to Mada in the drivers, named for what it does.
- Wait for a state, never for a fixed time. Polling goes through one wait_until helper with a deadline.
- In code, statuses, endpoints and fields come from ..\mada, never from guesses. In vault/, they
  come only from the PRD.
- Only a person approves a test case in vault/test-cases/.
- Runs are serial: reset and fault injection change shared state.
- Run everything through uv: uv run pytest, uv add for a new package.
