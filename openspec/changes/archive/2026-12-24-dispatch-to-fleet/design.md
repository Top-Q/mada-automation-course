# Design

## Context

The repo already has the API driver and the autouse reset (Lab 3), and page objects for the command center, the incident card and the dispatch dialog (Lab 2). The flow was walked through with playwright-cli on http://localhost:3000, and the timing was read in `..\mada\simulator\src\simulator.ts` and `..\mada\frontend\src`.

| Observed | Consequence |
|---|---|
| A card has `role=status`, a heading with the title, and the priority and status as separate exact texts. Its test id contains the generated incident id. | Find the card by its title, and the status by its text inside the card. |
| After a dispatch the card shows the ambulance code as plain text, with no label or test id. | Match `AMB-<digits>` inside the card. |
| The dispatch dialog preselects the first available ambulance in the fleet, and the fleet's order changes as updates arrive. | Never expect a fixed code. Read it from the card. |
| The Fleet Status Grid is a table with one row per ambulance, and the rows change order. | Find the row by its code cell, never by position. |
| The queue and the fleet reach the page in the same event. | Once the call's card is visible, the dialog has ambulances to offer. |
| An ambulance turns `ON_SCENE` by itself when it arrives, about one second for every 0.00035 degrees. | The ambulance must start away from the call, and the test needs a deadline for the drive. |
| A reset does not move the simulator's ambulances. They stay where earlier tests sent them, and for up to a second Mada shows the seeded positions instead. | Read the real positions before placing the call. |

## Goals / Non-Goals

**Goals:** one readable test for the new scenario, which gives the same answer on every run.

**Non-Goals:** more driver methods or page objects than this scenario needs, and parallel runs.

## Decisions

1. **The setup goes through the API.** The autouse `clean_mada` fixture resets Mada, and a `reported_call` fixture in the test module creates the call with `MadaApi.create_incident`. The intake form has its own test.
2. **The call is placed 0.01 degrees north of an available ambulance, and the test chooses that ambulance in the dialog.** It then drives for about 30 seconds: long enough to be seen `DISPATCHED`, and short enough to wait for `ON_SCENE`. A fixed location was rejected: an ambulance from an earlier run could be parked exactly there, and would arrive at once. Taking the ambulance that the dialog suggests was rejected too: it can be far away, so the drive has no known length.
3. **The driver gets `wait_for_fleet_update()`**, which waits until every ambulance has a new `updatedAt` and returns the fleet. It uses `wait_until`, like the driver's other waits.
4. **The expected ambulance comes from the call's card.** The test passes that code to the grid. Reading the dialog's selection would test what was requested, not what Mada assigned.
5. **Page objects**, following the `page-objects` skill:

   | Module in `pages/` | Change |
   |---|---|
   | `command_center_page.py` | `fleet_status_grid()` → `FleetPage` |
   | `incident_card.py` | public `status` locator, `ambulance()` → the code on the card |
   | `dispatch_dialog.py` | `ambulance(code)` chooses the ambulance to send |
   | `fleet_page.py` (new) | `ambulance(code)` → `FleetRow` |
   | `fleet_row.py` (new) | public `status` locator |

   The two `status` locators are public because the test asserts on them with `expect`. They match any known status, so a wrong one fails with the actual text instead of "element not found".
6. **The call gets a unique title**, because the card is found by its title.

## Risks / Trade-offs

- [Each run can move the ambulances a little further north, since the simulator is never reset] → The call is always placed relative to where they are now. Restarting Mada puts them back.
- [Accessible names in the dashboard may change] → Each locator is in one page object, so there is one place to fix.
