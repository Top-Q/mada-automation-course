---
id: API-DISPATCH
type: api
module: Call and Dispatch
source: "[[mada-prd#5.8 API]]"
aliases: ["POST /api/dispatch"]
---
# POST /api/dispatch

- **What it does:** Sends an ambulance to a call
- **When it refuses:** 400 when a field is missing or the ambulance is in MAINTENANCE; 404 when the ambulance or the call doesn’t exist

## Links

- [[ENT-CALL]]: Call
- [[ENT-AMBULANCE]]: Ambulance
