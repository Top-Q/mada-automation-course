---
id: REQ-TELEMETRY-04
type: requirement
module: Live Map and Fleet
source: "[[mada-prd#6.3 Telemetry]]"
aliases: ["Incomplete telemetry is ignored and logged"]
---
# Incomplete telemetry is ignored and logged

A telemetry message with missing fields is ignored, and a WARN entry is written to the log.

## Links

- [[CH-TELEMETRY]]: Telemetry (UDP)
- [[ENT-LOG-ENTRY]]: Log entry
