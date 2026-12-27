---
id: REQ-MAINT-03
type: requirement
module: Vehicle Maintenance
source: "[[mada-prd#9.1 What it does]]"
aliases: ["A BLOCKING fault puts the ambulance in MAINTENANCE"]
---
# A BLOCKING fault puts the ambulance in MAINTENANCE

A BLOCKING fault puts the ambulance in MAINTENANCE as soon as it is AVAILABLE. A MINOR fault waits for the next service.

## Links

- [[ENT-FAULT-REPORT]]: Fault report
- [[ENT-AMBULANCE]]: Ambulance
- [[BR-MAINT-01]]: Only an AVAILABLE ambulance enters MAINTENANCE
- [[BR-CALL-03]]: An ambulance in MAINTENANCE is never sent
