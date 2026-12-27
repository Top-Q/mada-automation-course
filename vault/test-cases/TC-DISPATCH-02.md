---
id: TC-DISPATCH-02
type: test-case
module: Call and Dispatch
requirements: ["[[REQ-DISPATCH-03]]"]
status: draft
approved_by:
---
# A call can't be dispatched when no ambulance is available

## Preconditions

- The dashboard is open
- No ambulance is AVAILABLE. To get there, report calls and send an ambulance to each of them, until the Fleet Status Grid shows no AVAILABLE ambulance.
- One more call, with the title "Chest pain" and the priority HIGH, is in the incident queue, with the status REPORTED

## Steps

1. On the card of the call "Chest pain", press Dispatch

## Expected result

- The Select Response Asset dialog says that no ambulance is available, and lists none
- Authorize Dispatch can't be pressed
- After the dialog is cancelled, the call still has the status REPORTED
