---
id: TC-RESOLVE-01
type: test-case
module: Call and Dispatch
requirements: ["[[REQ-RESOLVE-01]]", "[[REQ-RESOLVE-02]]", "[[REQ-REPORT-01]]", "[[REQ-REPORT-02]]"]
status: draft
approved_by:
---
# A resolved call leaves the queue and its report is completed

## Preconditions

- The dashboard is open
- A call with the title "Bicycle accident" and the priority MEDIUM is in the incident queue
- An ambulance was sent to the call, and the Fleet Status Grid shows that this ambulance is ON_SCENE

## Steps

1. On the card of the call "Bicycle accident", note the number of the call and the code of its ambulance
2. On the same card, press Resolve
3. Open the Fleet Status Grid
4. Open RabbitMQ Reports, and find the report with the number of the call
5. Wait until its status is COMPLETED, and open it

## Expected result

- The call is no longer in the incident queue
- The ambulance is AVAILABLE again
- The report is COMPLETED within 10 seconds after the call was resolved
- The report shows the response time, the scene duration, the distance, the fuel used and a short summary
