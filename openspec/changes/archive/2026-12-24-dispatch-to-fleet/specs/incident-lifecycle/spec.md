# Spec Delta

## MODIFIED Requirements

### Requirement: An available ambulance is dispatched to an incident
Mada SHALL dispatch an `AVAILABLE` ambulance to a `REPORTED` incident, mark both as `DISPATCHED`, and link the incident to that ambulance.

#### Scenario: Available ambulance is dispatched through the API
- **WHEN** `AMB-101` is dispatched to a newly reported incident through the API
- **THEN** the response is `200` with ambulance status `DISPATCHED`, incident status `DISPATCHED` and incident `ambulanceCode` `AMB-101`
- **AND** the incident list shows that incident as `DISPATCHED` with `ambulanceCode` `AMB-101`

#### Scenario: Reported incident is dispatched in the dashboard
- **GIVEN** a `REPORTED` incident with priority `MEDIUM`, and an available ambulance that is not already at the incident
- **WHEN** a dispatcher dispatches that ambulance to the incident in the dashboard
- **THEN** the incident's card shows `DISPATCHED` and the code of the ambulance assigned to it
- **AND** until that ambulance arrives, its row in the Fleet Status Grid shows `DISPATCHED`
- **AND** when it arrives, its row shows `ON_SCENE`
