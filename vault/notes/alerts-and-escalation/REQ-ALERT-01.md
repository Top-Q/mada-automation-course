---
id: REQ-ALERT-01
type: requirement
module: Alerts and Escalation
source: "[[mada-prd#12.1 What it does]]"
aliases: ["A call that waits too long raises an alert"]
---
# A call that waits too long raises an alert

A CRITICAL call that is still REPORTED after 2 minutes raises an alert. For any other call the limit is 10 minutes.

## Links

- [[ENT-ALERT]]: Alert
- [[ENT-CALL]]: Call
- [[TERM-TRIAGE-PRIORITY]]: Triage priority
