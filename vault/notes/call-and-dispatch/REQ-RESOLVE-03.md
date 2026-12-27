---
id: REQ-RESOLVE-03
type: requirement
module: Call and Dispatch
source: "[[mada-prd#5.4 Resolve]]"
aliases: ["A resolved call can’t be resolved again"]
---
# A resolved call can’t be resolved again

Mada refuses to resolve a call that is already RESOLVED.

## Links

- [[BR-CALL-04]]: A call is resolved only once
- [[API-RESOLVE]]: POST /api/incidents/:id/resolve
