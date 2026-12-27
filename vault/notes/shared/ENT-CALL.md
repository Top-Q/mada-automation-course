---
id: ENT-CALL
type: record
module: Shared
source: "[[mada-prd#4.1 Call]]"
aliases: ["Call"]
---
# Call

An emergency that was reported to Mada. The API and the map name it an incident.

A call has a number, a title, notes, a triage priority, a location, a status, the ambulance sent to it, and the times it was reported and resolved.

| Status | Meaning | What comes next |
| --- | --- | --- |
| REPORTED | The call was taken, and no ambulance is assigned | DISPATCHED |
| DISPATCHED | An ambulance was sent. The call keeps this status while the ambulance is on scene. | RESOLVED |
| RESOLVED | The call is closed | Nothing: this is final |

## Links

- [[ENT-AMBULANCE]]: Ambulance
- [[TERM-TRIAGE-PRIORITY]]: Triage priority
