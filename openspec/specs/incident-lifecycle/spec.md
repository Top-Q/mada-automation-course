# incident-lifecycle Specification

## Purpose

Defines how Mada takes an emergency incident from intake through dispatch to resolve, and which requests it refuses along the way.

## Requirements

### Requirement: A complete incident is accepted
Mada SHALL accept an incident that has a title, a priority and a location, and SHALL report it as `REPORTED` with no ambulance assigned.

#### Scenario: Complete incident is reported through the API
- **WHEN** an incident with title, priority `CRITICAL`, description, `lat` and `lng` is created through the API
- **THEN** the response is `201` with status `REPORTED`, the submitted title and priority, and no `ambulanceCode`
- **AND** the incident list contains the new incident

### Requirement: An incomplete incident is refused
Mada SHALL refuse an incident that is missing `title`, `priority`, `lat` or `lng`, and SHALL NOT create it.

#### Scenario: Required field is missing through the API
- **WHEN** an incident without one of `title`, `priority`, `lat` or `lng` is created through the API
- **THEN** the response is `400` with an error message
- **AND** the incident list is unchanged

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

### Requirement: An ambulance in maintenance is not dispatched
Mada SHALL refuse to dispatch an ambulance in `MAINTENANCE`, and SHALL leave the ambulance and the incident unchanged.

#### Scenario: Ambulance in maintenance is refused through the API
- **WHEN** `AMB-103`, which is in `MAINTENANCE`, is dispatched to a reported incident through the API
- **THEN** the response is `400` with an error message
- **AND** `AMB-103` is still `MAINTENANCE`
- **AND** the incident is still `REPORTED` with no `ambulanceCode`

### Requirement: An incident is resolved exactly once
Mada SHALL resolve an incident whose ambulance is on scene, free that ambulance and open a report job. Mada SHALL refuse to resolve the same incident again.

#### Scenario: On-scene incident is resolved through the API
- **WHEN** the ambulance dispatched to an incident is `ON_SCENE` and the incident is resolved through the API
- **THEN** the response is `200` with incident status `RESOLVED`, a `resolvedAt` time, the ambulance `AVAILABLE`, and a non-empty `jobId`

#### Scenario: Second resolve is refused through the API
- **WHEN** an incident that is already `RESOLVED` is resolved again through the API
- **THEN** the response is `400` with an error message
- **AND** the incident is still `RESOLVED`
