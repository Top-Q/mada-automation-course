# Mada PRD

## 1. Purpose

Mada is an emergency dispatch command center. A dispatcher takes an emergency call, sends an ambulance to it, follows the ambulance on a live map and closes the call. Around that core, Mada manages the crews, the vehicles, the hospitals and the supplies that a shift depends on. Mada is the training system of this course, not a real service.

| Module | What it is for |
| --- | --- |
| 5. Call and Dispatch | Taking a call, sending an ambulance, closing the call and reporting on it |
| 6. Live Map and Fleet | Following every ambulance, second by second |
| 7. Log and Sandbox | Tracing what happened, and testing Mada safely |
| 8. Shifts and Crews | Who is on duty, and on which ambulance |
| 9. Vehicle Maintenance | Keeping the ambulances fit for service |
| 10. Hospitals | Knowing which hospital can receive a patient, and warning it |
| 11. Medical Supplies | Keeping every ambulance stocked |
| 12. Alerts and Escalation | Making sure that nothing urgent waits unseen |

## 2. Users

| User | What they do in Mada |
| --- | --- |
| Dispatcher | Takes calls, sends ambulances and closes calls |
| Shift manager | Runs the shift: crews, coverage and handover |
| Crew member | Works on an ambulance as a driver or a medic |
| Fleet technician | Services and repairs the ambulances |
| Hospital coordinator | Keeps the hospital list up to date and answers pre-alerts |
| Supply clerk | Restocks the ambulances and the station store |
| Operations manager | Is responsible for all shifts, and gets the alerts that nobody answered |
| Support engineer | Traces problems in the system log |
| Tester | Resets Mada and injects faults |

## 3. Glossary

| Term | Meaning |
| --- | --- |
| Call | An emergency that was reported to Mada. The API and the map name it an incident. |
| Open call | A call that is REPORTED or DISPATCHED |
| Incident queue | The list of all open calls |
| Triage priority | How urgent a call is: LOW, MEDIUM, HIGH or CRITICAL |
| Dispatch | Sending an ambulance to a call. The dispatch dialog names the ambulance a response asset. |
| Resolve | Closing a call that has been handled |
| Fleet | All the ambulances |
| Telemetry | The position, speed and fuel that an ambulance sends |
| Shift | Eight hours of duty: morning from 07:00, evening from 15:00, night from 23:00 |
| Crew | The people on one ambulance during one shift |
| Handover | Passing the responsibility from one shift manager to the next |
| Pre-alert | A message that tells a hospital to expect a patient |
| Standard kit | The supplies that an ambulance of a given type must carry |
| Escalation | Sending an alert that nobody answered to the next person in charge |

## 4. Records shared by the modules

### 4.1 Call

A call has a number, a title, notes, a triage priority, a location, a status, the ambulance sent to it, and the times it was reported and resolved.

| Status | Meaning | What comes next |
| --- | --- | --- |
| REPORTED | The call was taken, and no ambulance is assigned | DISPATCHED |
| DISPATCHED | An ambulance was sent. The call keeps this status while the ambulance is on scene. | RESOLVED |
| RESOLVED | The call is closed | Nothing: this is final |

### 4.2 Ambulance

An ambulance has a code such as AMB-101, a type, a status, a position, a speed, a fuel level and a siren. The type is BASIC, ICU or MEDIC\_CYCLE (a motorcycle). The fleet has five ambulances.

| Status | Meaning | What comes next |
| --- | --- | --- |
| AVAILABLE | Free to be sent | DISPATCHED or MAINTENANCE |
| DISPATCHED | Driving to a call | ON\_SCENE |
| ON\_SCENE | Arrived at the call | AVAILABLE, when the call is resolved |
| MAINTENANCE | Out of service | AVAILABLE, when the service is done |

### 4.3 Report

A report belongs to one resolved call. Its status is PENDING, then PROCESSING, then COMPLETED. If it can’t be prepared, it is FAILED.

### 4.4 Log entry

A log entry has a time, a source, a level (INFO, WARN or ERROR) and a message. The sources are REST\_API, UDP\_AVL, MQTT and RABBITMQ\_WORKER.

## 5. Module: Call and Dispatch

The dispatcher records a call in a few seconds, sends an available ambulance to it, and resolves it so that the ambulance can take the next one. The shift manager reads a report on every resolved call.

### 5.1 Call intake

- The dispatcher opens the intake form with New Call, and enters a title, a triage priority and notes.
- The title and the priority are required. HIGH is selected when the form opens. Notes are optional.
- Mada sets the location of the call by itself, inside the Tel Aviv area.
- An accepted call enters the queue as REPORTED, with no ambulance assigned.
- Mada refuses a call that is missing a required detail, and does not create it.

### 5.2 Incident queue

- The queue shows every open call, with its number, title, notes, priority and status.
- A REPORTED call has a Dispatch button. A DISPATCHED call shows the code of its ambulance and has a Resolve button.
- When no call is open, the dashboard says that the queue is clear.

### 5.3 Dispatch

- The dispatcher opens the dispatch dialog from the call in the queue, or from a call selected on the map.
- The dialog lists only AVAILABLE ambulances and suggests the first one. The dispatcher can choose another.
- When no ambulance is available, the dialog says so and the dispatch can’t be confirmed.
- When the dispatcher confirms, the call and the ambulance both become DISPATCHED, and the call shows the code of its ambulance.
- The ambulance turns on its siren and drives to the call. When it arrives, it becomes ON\_SCENE.

### 5.4 Resolve

- When the ambulance is on scene and the crew has finished, the dispatcher resolves the call.
- The call becomes RESOLVED and leaves the queue and the map. Its ambulance becomes AVAILABLE again.
- Mada refuses to resolve a call that is already RESOLVED.

### 5.5 Incident report

- Resolving a call starts a report on it. It is prepared in the background, so the dispatcher can keep working, and it is COMPLETED within 10 seconds.
- A completed report shows the response time, the scene duration, the distance, the fuel used and a short summary in words. The response time, the distance and the fuel used are estimates.
- The user can export a completed report as a JSON file.
- When the report service can’t be reached, the call is still resolved, and its report is FAILED and shows the reason.

### 5.6 Rules

1. An ambulance handles one call at a time.
2. A call has at most one ambulance.
3. An ambulance in MAINTENANCE is never sent to a call.
4. A call is resolved only once.
5. Every resolved call has exactly one report.
6. A failed report never keeps a call open.

### 5.7 Screens

| Screen | Title or menu name | What is on it |
| --- | --- | --- |
| Dashboard | Live Dispatch Map | The live map, the incident queue and the New Call button |
| Intake form | Emergency Intake Form | Emergency Title, Triage Priority, Dispatcher Intake Notes, Intake Call and Cancel |
| Dispatch dialog | Select Response Asset | The call’s title and notes, the list of ambulances, Authorize Dispatch and Cancel |
| Reports | RabbitMQ Reports | One card per report, newest first. A card opens to show the report, and has Export JSON when the report is completed. |

### 5.8 API

| Request | What it does | When it refuses |
| --- | --- | --- |
| `POST /api/incidents` | Creates a call from a title, a priority and a location; notes are optional | 400 when a required field is missing |
| `GET /api/incidents` | Lists all calls, resolved ones too |  |
| `POST /api/dispatch` | Sends an ambulance to a call | 400 when a field is missing or the ambulance is in MAINTENANCE; 404 when the ambulance or the call doesn’t exist |
| `POST /api/incidents/:id/resolve` | Resolves a call, frees its ambulance and starts its report | 400 when it is already resolved; 404 when it doesn’t exist |
| `GET /api/reports` | Lists the reports |  |

## 6. Module: Live Map and Fleet

Everyone in the control room sees where every ambulance is, and the shift manager knows what the fleet can handle.

### 6.1 Live map

- The map shows a marker for every open call and for every ambulance. It opens centered on Tel Aviv, and the user can zoom in and out.
- An ambulance marker shows its status, and a motorcycle looks different from an ambulance van.
- When the user clicks a call on the map, its title appears above the queue. If the call is REPORTED, a Dispatch button appears next to it. The user can clear the selection.

### 6.2 Fleet status

- The fleet grid shows every ambulance with its code, type, status, speed, fuel and siren (ACTIVE or STANDBY).
- Fuel below 20% is shown in red.
- The Siren and Service buttons only show a confirmation message. They don’t change the ambulance.

### 6.3 Telemetry

- Every ambulance sends its position, speed and fuel once a second. Mada updates the map and the fleet grid from it.
- A speed above 130 km/h writes a WARN entry to the log.
- Fuel below 15% writes an ERROR entry to the log.
- A telemetry message with missing fields is ignored, and a WARN entry is written to the log.

### 6.4 Rules

1. All users see the same calls and the same fleet.
2. The position on the map always comes from the ambulance itself. Nobody can move an ambulance by hand.

### 6.5 Screens and interfaces

| Name | Kind | What it carries or shows |
| --- | --- | --- |
| Fleet Status Grid | Screen | One row per ambulance |
| `GET /api/ambulances` | API | The fleet |
| Telemetry (UDP) | Channel, ambulance to Mada | Code, position, speed and fuel |
| Ambulance status (MQTT) | Channel, ambulance to Mada | Status, siren and fuel |
| Dispatch order (MQTT) | Channel, Mada to ambulance | The number and location of the call |
| Live updates (`GET /api/events`) | Channel, Mada to dashboard | Changes to calls and ambulances |

## 7. Module: Log and Sandbox

The support engineer traces a problem in the log. The tester starts every test clean and can make Mada fail on purpose.

### 7.1 System log

- Mada writes a log entry when a call is reported, dispatched or resolved, when an ambulance changes status, and when a report is started and completed.
- The log screen shows the latest 100 entries, newest first. The user can filter them by source and by level.

### 7.2 Sandbox controls

- Reset deletes all calls, reports and log entries, and turns off every fault. Mada then has its five ambulances and one REPORTED call, Cardiac Emergency.
- The tester can slow down every request by up to 4 seconds.
- The tester can simulate a database outage. Every request then fails, except the sandbox controls.
- The tester can simulate an outage of the report service.
- When Mada can’t complete an action, the user sees a message with the reason, and the call and the ambulance stay as they were.

### 7.3 Screens and API

| Name | Kind | What it shows or does |
| --- | --- | --- |
| System Events Kernel | Screen | The log entries, the source and level filters, and a refresh button |
| QA Sandbox Portal | Screen | Reset, the request delay and the two outage switches |
| `GET /api/logs` | API | The latest 100 log entries |
| `POST /api/qa/reset` | API | Resets Mada |
| `POST /api/qa/mock-error` | API | Sets the request delay and the outages |

## 8. Module: Shifts and Crews

The shift manager knows who is on duty, and every ambulance starts the shift with a full crew.

### 8.1 What it does

- The shift manager plans the roster up to four weeks ahead, by assigning crew members to a shift and an ambulance.
- A BASIC or ICU ambulance has a driver and a medic. A MEDIC\_CYCLE has one medic. An ICU medic must hold an intensive care certificate.
- When a crew member reports sick, Mada suggests replacements who are free and hold the right certificate.
- At the start of a shift, every crew member checks in on the ambulance they are assigned to.
- At the end of a shift, the shift manager writes a handover note. Mada adds the open calls and the ambulances in MAINTENANCE to it.
- The next shift manager confirms the handover, and is in charge from that moment.

### 8.2 Rules

1. A crew member is on one ambulance per shift.
2. A crew member rests at least 11 hours between two shifts.
3. A shift can start only when every ambulance that isn’t in MAINTENANCE has a full crew.
4. There is always exactly one shift manager in charge.

### 8.3 Records and screens

| Name | Kind | What it holds |
| --- | --- | --- |
| Roster | Record | Who works on which ambulance, for every shift |
| Certificate | Record | What a crew member is qualified to do, and until when |
| Handover note | Record | The open calls, the vehicles out of service and the manager’s remarks |
| Roster board | Screen | Four weeks of shifts, with the missing places marked |
| Shift handover | Screen | The handover note and the confirm button |

## 9. Module: Vehicle Maintenance

The fleet technician services every ambulance on time, and a faulty vehicle never leaves the station.

### 9.1 What it does

- Mada plans a service for every ambulance after 10,000 km or six months, whichever comes first.
- A crew member reports a fault with a description and a severity: MINOR or BLOCKING.
- A BLOCKING fault puts the ambulance in MAINTENANCE as soon as it is AVAILABLE. A MINOR fault waits for the next service.
- The technician opens a work order for a service or a fault, and records the parts and the hours.
- When every item on the service checklist is done, the technician closes the work order and the ambulance becomes AVAILABLE.
- The service history of an ambulance shows all its closed work orders.

### 9.2 Rules

1. Only an AVAILABLE ambulance can enter MAINTENANCE.
2. An ambulance has at most one open work order.
3. At most two ambulances are in planned service at the same time.

### 9.3 Records and screens

| Name | Kind | What it holds |
| --- | --- | --- |
| Fault report | Record | The ambulance, the description, the severity and who reported it |
| Work order | Record | The service or the fault, the checklist, the parts and the hours |
| Service calendar | Screen | The planned services of the next three months |
| Workshop board | Screen | The open work orders and their progress |

## 10. Module: Hospitals

The dispatcher knows which hospital can receive a patient, and the hospital is ready when the patient arrives.

### 10.1 What it does

- The hospital list shows every hospital with its address, its departments and its number of free emergency beds.
- The hospital coordinator updates the free beds. A number older than 30 minutes is marked as outdated.
- A hospital that can’t take more patients is set to DIVERTING. Otherwise it is OPEN.
- For an open call, Mada suggests the three nearest hospitals that are OPEN and have the department the patient needs.
- The dispatcher sends a pre-alert to a hospital, with the call’s title, triage priority and notes.
- The hospital coordinator confirms or declines the pre-alert. When it is declined, Mada suggests the next hospital.

### 10.2 Rules

1. A pre-alert is never sent to a hospital that is DIVERTING.
2. A call has at most one confirmed pre-alert.
3. A pre-alert doesn’t change the status of the call or the ambulance.

### 10.3 Records and screens

| Name | Kind | What it holds |
| --- | --- | --- |
| Hospital | Record | The address, the departments, the free beds and the status |
| Pre-alert | Record | The call, the hospital and the answer: SENT, CONFIRMED or DECLINED |
| Hospital list | Screen | All hospitals, with filters by department and status |
| Pre-alert inbox | Screen | The pre-alerts of one hospital, newest first |

## 11. Module: Medical Supplies

Every ambulance carries what its crew needs, and nothing on board is out of date.

### 11.1 What it does

- Every ambulance type has a standard kit: a list of supplies with a minimum quantity for each.
- After a call is resolved, the crew records the supplies they used.
- When a supply falls below its minimum, Mada creates a restock request for that ambulance.
- The supply clerk fills the request from the station store, and the crew confirms what they received.
- Mada marks supplies that expire within 30 days, and adds them to the next restock request.
- When the station store runs low, Mada prepares a purchase order for the supply clerk to approve.

### 11.2 Rules

1. An expired supply is never counted as stock.
2. Controlled drugs need the signatures of two crew members.
3. A restock request is closed only after the crew confirms it.

### 11.3 Records and screens

| Name | Kind | What it holds |
| --- | --- | --- |
| Supply item | Record | The name, the quantity, the minimum and the expiry date |
| Restock request | Record | The ambulance and the missing supplies |
| Purchase order | Record | What the station store needs to buy |
| Ambulance stock | Screen | The kit of one ambulance, with the missing and expiring supplies marked |
| Station store | Screen | The stock of the station and the open requests |

## 12. Module: Alerts and Escalation

The shift manager hears about a problem while it can still be solved.

### 12.1 What it does

- A CRITICAL call that is still REPORTED after 2 minutes raises an alert. For any other call the limit is 10 minutes.
- An alert is raised when no ambulance is AVAILABLE.
- An alert is raised when the fuel of an ambulance falls below 15%.
- An alert goes to the shift manager in charge, and is OPEN until they acknowledge it. Then it is ACKNOWLEDGED.
- An alert that isn’t acknowledged within 3 minutes is escalated to the operations manager.
- When the cause of an alert is gone, Mada closes the alert by itself.

### 12.2 Rules

1. One cause raises one alert, however long it lasts.
2. An escalated alert stays visible to the shift manager.
3. Alerts are never deleted. Closed alerts stay in the history.

### 12.3 Records and screens

| Name | Kind | What it holds |
| --- | --- | --- |
| Alert | Record | The cause, the time, who it went to and the status: OPEN, ACKNOWLEDGED or CLOSED |
| Alert center | Screen | The open alerts, the most urgent first |
| Alert history | Screen | All closed alerts, with filters by cause and by shift |

## 13. Quality targets

- Changes to calls and ambulances appear on every open dashboard within 2 seconds, without a page refresh.
- New reports and log entries appear on their screens within 5 seconds.
- A dispatcher can keep working while a report is prepared.

## 14. Out of scope

Login and permissions, route calculation on real streets, payroll, patient medical records and billing.
