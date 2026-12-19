# Apartment Viewings

Apartment Viewings is a system for organizing apartment viewings between tenants and landlords. Tenants can browse available apartments, select a suitable time and submit a viewing request. Landlords can confirm or reject requests, while an external Calendar Service helps organize appointments. The system replaces manual scheduling through phone calls and messages, reducing double bookings and misunderstandings.

| | |
|---|---|
| **Author** | Мальованчук Юліанна, ІПЗ-32 |
| **Roles** | Tenant, Landlord |
| **Main use case** | Request Viewing |
| **Entity with a life cycle** | ViewingRequest: Requested, Confirmed, Rejected, Cancelled, Completed |
| **External system** | Calendar Service |

## Labs

| Lab | What is in it | Page |
|---|---|---|
| 1 — Requirements | use case diagram; the specification of one use case | [docs/1-requirements](docs/1-requirements/README.md) |
| 2 — Structure and data | class diagram; ERD; how one maps to the other | [docs/2-structure](docs/2-structure/README.md) |
| 3 — Behavior | one sequence diagram; one state machine with its state-event table | [docs/3-behavior](docs/3-behavior/README.md) |
| 4 — Architecture | C4 model: system context and container views; one decision record | [docs/4-architecture](docs/4-architecture/README.md) |
| 5 — Build and check | the code of the main use case, and the code compared with the models | [docs/5-build](docs/5-build/README.md) |

How AI was used: [docs/ai-log.md](docs/ai-log.md).

## Business rules

The rules of your subject area that the system must keep, whoever uses it. Write two in Lab 1; add a row whenever
you find another one (a guard or a time event of your state machine in Lab 3 is a business rule too).

| # | Rule |
|---|---|
| BR-1 | Only one active viewing request (Requested or Confirmed) is allowed per apartment time slot. |
| BR-2 | A viewing request can be cancelled only before the scheduled viewing starts. |
| BR-3 | A viewing request can be created only for a future viewing slot. |
| BR-4 | A viewing request can be confirmed only before the scheduled viewing starts. |
| BR-5 | A confirmed viewing can be completed only after the scheduled viewing ends. |
| BR-6 | Confirming a viewing creates a calendar event; cancelling a confirmed viewing removes it. |

<!-- Everything marked TODO is yours to replace. When a lab is finished, no TODO is left on its page. -->
