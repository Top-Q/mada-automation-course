# Proposal

## Why

Dispatching an ambulance to a call is Mada's core flow. The release gate checks it through the API, but nothing checks what the dispatcher sees. QA needs to know that a dispatch made in the dashboard shows up both on the call's card and on the ambulance that was assigned to it.

## What Changes

- Add one dashboard test in `tests/ui/`. It dispatches a reported call, sees the card turn `DISPATCHED` with the code of the assigned ambulance, and sees that ambulance go from `DISPATCHED` to `ON_SCENE` in the Fleet Status Grid.
- The test's setup goes through the API driver: Mada is reset and a MEDIUM call is created there. The dashboard is used only for the dispatch and the checks.
- Add page objects for the fleet grid and its rows, and extend the ones for the command center, the incident card and the dispatch dialog.
- Add one method to the API driver that waits for the simulator's next update of the whole fleet.

The test is marked `ui`, not `smoke`: its failures are reported but do not block a release.

## Out of Scope

- Creating a call in the dashboard, which `test_new_call.py` covers.
- Resolving the call, and the live map.
- Refused dispatches and the case of no available ambulance.
- Checking which ambulance the dialog preselects: the test chooses the one near the call.
- Changing Mada, and changes to the release gate.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `incident-lifecycle`: the requirement "An available ambulance is dispatched to an incident" gets a scenario in the dashboard.

## Impact

- New: `pages/fleet_page.py`, `pages/fleet_row.py`, `tests/ui/test_dispatch_to_fleet.py`.
- Changed: `pages/command_center_page.py`, `pages/incident_card.py`, `pages/__init__.py`, `drivers/api/mada_api.py`. Only additions, so the existing tests are not affected.
- No new dependencies. Mada must be running, with the UI on port 3000 and the API on port 3001.
