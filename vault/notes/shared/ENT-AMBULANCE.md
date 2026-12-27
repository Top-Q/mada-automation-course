---
id: ENT-AMBULANCE
type: record
module: Shared
source: "[[mada-prd#4.2 Ambulance]]"
aliases: ["Ambulance"]
---
# Ambulance

An ambulance has a code such as AMB-101, a type, a status, a position, a speed, a fuel level and a siren. The type is BASIC, ICU or MEDIC\_CYCLE (a motorcycle). The fleet has five ambulances.

| Status | Meaning | What comes next |
| --- | --- | --- |
| AVAILABLE | Free to be sent | DISPATCHED or MAINTENANCE |
| DISPATCHED | Driving to a call | ON\_SCENE |
| ON\_SCENE | Arrived at the call | AVAILABLE, when the call is resolved |
| MAINTENANCE | Out of service | AVAILABLE, when the service is done |
