# Lab 3 — Behavior

## Sequence diagram: UC2 Request Viewing

```mermaid
sequenceDiagram
    actor Tenant
    participant Web as Web App
    participant API
    participant DB as Database

    Tenant->>Web: Select apartment
    Web->>API: GET /apartments/{id}/slots
    API->>DB: Find available future viewing slots
    DB-->>API: List of viewing slots
    API-->>Web: 200 OK with slots

    alt No available slots
        Web-->>Tenant: No viewing slots available
    else Available slots exist
        Web-->>Tenant: Display available slots
        Tenant->>Web: Select slot and submit request
        Web->>API: POST /viewing-requests
        API->>DB: Check selected slot and active requests
        DB-->>API: Slot details and request status

        alt Slot already occupied
            API-->>Web: 409 Conflict
            Web-->>Tenant: Slot unavailable
        else Slot is in the past
            API-->>Web: 422 Unprocessable Entity
            Web-->>Tenant: Select a future slot
        else Slot is available
            API->>DB: Insert ViewingRequest as Requested
            DB-->>API: Saved request
            API-->>Web: 201 Created with request
            Web-->>Tenant: Display request ID and status
        end
    end
```

In extension 4b, the Tenant returns to the slot selection and requests the available slots again.

### How it follows the use case

| Use case | In the diagram |
|---|---|
| Step 1 | Tenant selects an apartment. |
| Step 2 | API queries Database and returns available slots. |
| Step 3 | Tenant selects a slot and submits POST /viewing-requests. |
| Step 4 | API checks the selected slot and active requests. |
| Step 5 | Database stores the ViewingRequest with Requested status. |
| Step 6 | Web App displays the request identifier and status. |
| Extension 2a | No available slots branch. |
| Extension 4a | Slot already occupied, 409 Conflict. |
| Extension 4b | Slot is in the past, 422 Unprocessable Entity. |

## State machine: ViewingRequest

```mermaid
stateDiagram-v2
    direction LR

    [*] --> Requested : request [future and free slot]

    Requested --> Confirmed : confirm [before slot start] / add calendar event
    Requested --> Rejected : rejectViewing / release slot
    Requested --> Cancelled : cancel [before slot start] / release slot

    Confirmed --> Cancelled : cancel [before slot start] / remove calendar event
    Confirmed --> Completed : complete [after slot end]

    Rejected --> [*]
    Cancelled --> [*]
    Completed --> [*]
```

The states match the ViewingRequestStatus enumeration in the [class diagram](../2-structure/README.md).

## State-event table

| State / Event | confirm | rejectViewing | cancel | complete |
|---|---|---|---|---|
| Requested | Confirmed, if before slot start; otherwise reject | Rejected | Cancelled, if before slot start; otherwise reject | reject |
| Confirmed | reject | reject | Cancelled, if before slot start; otherwise reject | Completed, if after slot end; otherwise reject |
| Rejected | reject | reject | reject | reject |
| Cancelled | reject | reject | reject | reject |
| Completed | reject | reject | reject | reject |

Rejected, Cancelled and Completed are final states.

## Findings

| # | Cell | What the table showed | Decision |
|---|---|---|---|
| F1 | Requested × confirm | A request could be confirmed after the scheduled viewing has already started. | Add the guard "before slot start" to the confirmation transition. |
| F2 | Cancelled × confirm | A landlord may attempt to confirm a request that the tenant has already cancelled. | Reject the operation. The current state must be checked before every transition. |
| F3 | Confirmed × cancel | Cancelling a confirmed request must also remove its calendar appointment. | Allow cancellation before the slot starts and remove the calendar event. |

## Tests that follow from the model

| Test | Events | Expected | Covers |
|---|---|---|---|
| TC1 | request, confirm before start, complete after end | Completed | Main path |
| TC2 | request, cancel before start, confirm | Cancelled; confirmation rejected | Invalid transition |
| TC3 | request, confirm before start, cancel after start | Confirmed; cancellation rejected | Time guard |
| TC4 | request, rejectViewing | Rejected | Rejection path |
