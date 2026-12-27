---
id: REQ-RESOLVE-02
type: requirement
module: Call and Dispatch
source: "[[mada-prd#5.4 Resolve]]"
aliases: ["A resolved call leaves the queue and frees its ambulance"]
---
# A resolved call leaves the queue and frees its ambulance

The call becomes RESOLVED and leaves the queue and the map. Its ambulance becomes AVAILABLE again.

## Links

- [[SCR-DASHBOARD]]: Dashboard
- [[API-RESOLVE]]: POST /api/incidents/:id/resolve
- [[ENT-AMBULANCE]]: Ambulance
