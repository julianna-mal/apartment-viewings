# Lab 1 — Requirements

## Use case diagram

![Use case diagram](use-case-diagram.svg)

Source: [use-case-diagram.puml](use-case-diagram.puml)

| Actor | Kind | What they want from the system |
|---|---|---|
| **Tenant** | Primary, a person | Browse apartments, request and cancel viewings. |
| **Landlord** | Primary, a person | Publish apartments, confirm, reject and complete viewings. |
| **Calendar Service** | Supporting, an external system | Synchronize confirmed and cancelled viewing appointments. |

## Use case specification: UC2 Request Viewing

| Field | Content |
|---|---|
| **Primary actor** | Tenant |
| **Level** | User goal |
| **Precondition** | The Tenant is registered and an apartment is published. |
| **Success guarantee** | A ViewingRequest is stored with the Requested status and associated with the Tenant and the selected ViewingSlot. |

**Main success scenario**

1. The Tenant selects an apartment.
2. The system displays available future viewing slots.
3. The Tenant selects a viewing slot and submits a request.
4. The system checks that the selected slot is in the future and has no active viewing request.
5. The system creates a ViewingRequest with the Requested status.
6. The system displays the request identifier and its status to the Tenant.

**Extensions**

- **2a.** No viewing slots are available:
  The system informs the Tenant that no viewing slots are available. The use case ends.

- **4a.** The selected slot already has an active viewing request:
  The system rejects the request and informs the Tenant that the slot is unavailable. No new request is stored. The use case ends.

- **4b.** The selected slot is in the past:
  The system rejects the request and asks the Tenant to select a future slot. The use case continues at step 2.

**Words used above.**

- ViewingRequest — a request submitted by a Tenant to view an apartment.
- ViewingSlot — a scheduled time interval for viewing an apartment.
- Active request — a request with the Requested or Confirmed status.
