---
id: TC-DISPATCH-01
type: test-case
module: Call and Dispatch
requirements: ["[[REQ-DISPATCH-02]]", "[[REQ-DISPATCH-04]]"]
status: draft
approved_by:
---
# The dispatcher sends a different ambulance than the suggested one

## Preconditions

- The dashboard is open
- A call with the title "Fall from a ladder" and the priority MEDIUM is in the incident queue, with the status REPORTED
- At least two ambulances are AVAILABLE

## Steps

1. On the card of the call "Fall from a ladder", press Dispatch
2. In the Select Response Asset dialog, note which ambulance is suggested
3. Choose another ambulance from the list, and note its code
4. Press Authorize Dispatch

## Expected result

- Every ambulance in the list is AVAILABLE
- The dialog closes, and the call has the status DISPATCHED
- The call shows the code of the ambulance that was chosen, not of the suggested one
- In the Fleet Status Grid, the suggested ambulance is still AVAILABLE
