---
id: REQ-INTAKE-05
type: requirement
module: Call and Dispatch
source: "[[mada-prd#5.1 Call intake]]"
aliases: ["A call that misses a detail is refused"]
---
# A call that misses a detail is refused

Mada refuses a call that is missing a required detail, and does not create it.

## Links

- [[API-CREATE-CALL]]: POST /api/incidents
- [[REQ-SANDBOX-05]]: A failed action shows why and changes nothing
