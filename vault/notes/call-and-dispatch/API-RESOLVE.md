---
id: API-RESOLVE
type: api
module: Call and Dispatch
source: "[[mada-prd#5.8 API]]"
aliases: ["POST /api/incidents/:id/resolve"]
---
# POST /api/incidents/:id/resolve

- **What it does:** Resolves a call, frees its ambulance and starts its report
- **When it refuses:** 400 when it is already resolved; 404 when it doesn’t exist

## Links

- [[ENT-CALL]]: Call
