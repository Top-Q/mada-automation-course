# IDs of the notes

A numbered ID follows the order of the PRD: the first bullet of 5.3 is `REQ-DISPATCH-01`, the second
is `REQ-DISPATCH-02`.

## Requirements and rules

| Module | Requirements (PRD section) | Rules (PRD section) |
| --- | --- | --- |
| Call and Dispatch | `REQ-INTAKE` (5.1), `REQ-QUEUE` (5.2), `REQ-DISPATCH` (5.3), `REQ-RESOLVE` (5.4), `REQ-REPORT` (5.5) | `BR-CALL` (5.6) |
| Live Map and Fleet | `REQ-MAP` (6.1), `REQ-FLEET` (6.2), `REQ-TELEMETRY` (6.3) | `BR-FLEET` (6.4) |
| Log and Sandbox | `REQ-LOG` (7.1), `REQ-SANDBOX` (7.2) | |
| Shifts and Crews | `REQ-SHIFT` (8.1) | `BR-SHIFT` (8.2) |
| Vehicle Maintenance | `REQ-MAINT` (9.1) | `BR-MAINT` (9.2) |
| Hospitals | `REQ-HOSPITAL` (10.1) | `BR-HOSPITAL` (10.2) |
| Medical Supplies | `REQ-SUPPLY` (11.1) | `BR-SUPPLY` (11.2) |
| Alerts and Escalation | `REQ-ALERT` (12.1) | `BR-ALERT` (12.2) |

The quality targets (13) are `NFR-01`, `NFR-02` and `NFR-03`.

## Screens and APIs of Call and Dispatch

| In the PRD | ID |
| --- | --- |
| Dashboard | `SCR-DASHBOARD` |
| Intake form | `SCR-INTAKE-FORM` |
| Dispatch dialog | `SCR-DISPATCH-DIALOG` |
| Reports | `SCR-REPORTS` |
| `POST /api/incidents` | `API-CREATE-CALL` |
| `GET /api/incidents` | `API-LIST-CALLS` |
| `POST /api/dispatch` | `API-DISPATCH` |
| `POST /api/incidents/:id/resolve` | `API-RESOLVE` |
| `GET /api/reports` | `API-LIST-REPORTS` |

## Other types

| Type | ID | Example |
| --- | --- | --- |
| `record` | `ENT-` and the name | `ENT-CALL` |
| `user` | `USR-` and the name | `USR-DISPATCHER` |
| `term` | `TERM-` and the term | `TERM-OPEN-CALL` |
| `channel` | `CH-` and the name | `CH-TELEMETRY` |
| `quality` | `NFR-` and a number | `NFR-01` |
| `test-case` | `TC-`, the area and a number | `TC-DISPATCH-01` |
