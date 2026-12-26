# Design

## Context

The repo has page objects and one UI test, but no driver and no `tests/conftest.py`. What Mada does, read in `..\mada\backend\src\server.ts` and `..\mada\simulator\src\simulator.ts`:

- `POST /api/qa/reset` reseeds the database: `AMB-103` is in `MAINTENANCE`, the other four ambulances are `AVAILABLE`, and there is one `REPORTED` incident. It also clears injected faults. Ids keep counting up.
- Reset does not reset the simulator. An ambulance that an earlier test sent out keeps driving, and can report `ON_SCENE` after the next reset.
- Right after a reset, the API returns the seeded position of an ambulance. The simulator overwrites it with the real one on its next update, about once a second.
- The simulator reports `ON_SCENE` by itself when the ambulance arrives, so an ambulance's status changes after a dispatch without any action from the test.
- There is no endpoint for one ambulance or one incident, only the lists.

## Goals / Non-Goals

**Goals:** a small driver that UI tests can reuse, and tests that give the same answer on every run.

**Non-Goals:** a client for every endpoint, response schema validation, retries.

## Decisions

1. **The driver returns the raw response and never raises on 4xx.** Refusal tests assert on the status code. If the driver raised, every one of them would have to catch an exception.
2. **`get_ambulance(code)` and `get_incident(id)` filter the list endpoints**, because Mada has no endpoint for a single one.
3. **All polling goes through one helper, `wait_until`**, in `drivers/wait.py`. It has a deadline, and its error names what it waited for and the last value it saw.
4. **An autouse fixture resets Mada before every test** and fails the test if the reset fails. When Mada is down, the gate is red.
5. **Tests create their own incident** and do not use the seeded one. They rely only on the seeded ambulance codes.
6. **The ambulance's status is asserted only in the responses of dispatch and resolve.** A later GET could already show `ON_SCENE`. `AMB-103` is the exception: the simulator never moves an ambulance in maintenance.
7. **The resolve tests bring the incident to the ambulance.** They wait for the next position update of `AMB-101` (up to 5 s), create the incident at that position, dispatch, and wait for `ON_SCENE` (up to 15 s). The ambulance is then at most a few steps away, wherever earlier tests left it.
8. **Random values are checked for presence only:** ids, `jobId` and `resolvedAt`.

## Risks / Trade-offs

- [An ambulance from an earlier test reports `ON_SCENE` during the next one] → decisions 6 and 7: no test depends on an ambulance's status after a reset.
- [Something else creates incidents during a run, and the "list is unchanged" check fails] → runs are serial, and nobody uses Mada during a gate run.
