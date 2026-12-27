---
id: REQ-SANDBOX-03
type: requirement
module: Log and Sandbox
source: "[[mada-prd#7.2 Sandbox controls]]"
aliases: ["A database outage can be simulated"]
---
# A database outage can be simulated

The tester can simulate a database outage. Every request then fails, except the sandbox controls.

## Links

- [[SCR-SANDBOX]]: Sandbox
- [[API-FAULTS]]: POST /api/qa/mock-error
- [[REQ-SANDBOX-05]]: A failed action shows why and changes nothing
