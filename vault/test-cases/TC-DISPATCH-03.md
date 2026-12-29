---
id: TC-DISPATCH-03
type: test-case
module: Call and Dispatch
requirements: ["[[REQ-INTAKE-03]]", "[[REQ-DISPATCH-04]]", "[[REQ-DISPATCH-05]]", "[[REQ-MAP-01]]", "[[REQ-MAP-02]]"]
status: draft
approved_by:
---
# A dispatched ambulance drives to the call and arrives

## Preconditions

- The dashboard is open, and the map is visible
- At least one ambulance is AVAILABLE

## Steps

1. Press New Call, enter the title "Chest pain at the bus stop" and the priority HIGH, and press Intake Call
2. On the card of the new call, press Dispatch
3. In the Select Response Asset dialog, press Authorize Dispatch, and note the code of the ambulance on the card
4. Follow this ambulance on the map until it stops

## Expected result

- The new call is on the map
- The call has the status DISPATCHED, and the ambulance's marker on the map shows DISPATCHED
- The ambulance's marker moves towards the call
- The marker reaches the call, and shows ON_SCENE
