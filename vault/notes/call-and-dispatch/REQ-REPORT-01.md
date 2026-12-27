---
id: REQ-REPORT-01
type: requirement
module: Call and Dispatch
source: "[[mada-prd#5.5 Incident report]]"
aliases: ["A report is COMPLETED within 10 seconds"]
---
# A report is COMPLETED within 10 seconds

Resolving a call starts a report on it. It is prepared in the background, so the dispatcher can keep working, and it is COMPLETED within 10 seconds.

## Links

- [[BR-CALL-05]]: Every resolved call has one report
- [[API-RESOLVE]]: POST /api/incidents/:id/resolve
- [[ENT-REPORT]]: Report
