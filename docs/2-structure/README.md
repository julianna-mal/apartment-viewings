# Lab 2 — Structure and data

## Class diagram (domain model)

```mermaid
classDiagram
    direction LR

    class Tenant {
        String fullName
        String email
    }

    class Landlord {
        String fullName
        String email
    }

    class Apartment {
        String address
        String description
        Decimal monthlyRent
        Boolean published
    }

    class ViewingSlot {
        DateTime startsAt
        DateTime endsAt
    }

    class ViewingRequest {
        DateTime requestedAt
        ViewingRequestStatus status
    }

    class ViewingRequestStatus {
        <<enumeration>>
        Requested
        Confirmed
        Rejected
        Cancelled
        Completed
    }

    Landlord "1" -- "0..*" Apartment : publishes
    Apartment "1" -- "0..*" ViewingSlot : offers
    Tenant "1" -- "0..*" ViewingRequest : submits
    ViewingSlot "1" -- "0..*" ViewingRequest : receives
    ViewingRequest ..> ViewingRequestStatus
```

### How to read it

- A Landlord can publish multiple Apartments; each Apartment belongs to exactly one Landlord.
- An Apartment can offer multiple ViewingSlots; each ViewingSlot belongs to exactly one Apartment.
- A Tenant can submit multiple ViewingRequests; each ViewingRequest belongs to exactly one Tenant.
- A ViewingSlot can receive multiple ViewingRequests over time; each ViewingRequest refers to exactly one ViewingSlot.
- ViewingRequestStatus defines the five possible states of a viewing request.

A rule that the diagram cannot show: only one active ViewingRequest is allowed for each ViewingSlot.

## ERD

```mermaid
erDiagram
    landlords ||--o{ apartments : publishes
    apartments ||--o{ viewing_slots : offers
    tenants ||--o{ viewing_requests : submits
    viewing_slots ||--o{ viewing_requests : receives

    tenants {
        integer id PK
        string full_name
        string email
    }

    landlords {
        integer id PK
        string full_name
        string email
    }

    apartments {
        integer id PK
        integer landlord_id FK
        string address
        string description
        decimal monthly_rent
        boolean published
    }

    viewing_slots {
        integer id PK
        integer apartment_id FK
        datetime starts_at
        datetime ends_at
    }

    viewing_requests {
        integer id PK
        integer tenant_id FK
        integer viewing_slot_id FK
        datetime requested_at
        string status
    }
```

## From the class diagram to the ERD

| In the class diagram | In the ERD | Rule used |
|---|---|---|
| Tenant | tenants | Domain class becomes a table. |
| Landlord | landlords | Domain class becomes a table. |
| Apartment | apartments | Domain class becomes a table. |
| ViewingSlot | viewing_slots | Domain class becomes a table. |
| ViewingRequest | viewing_requests | Domain class becomes a table. |
| Landlord — Apartment | apartments.landlord_id | Foreign key on the many side. |
| Apartment — ViewingSlot | viewing_slots.apartment_id | Foreign key on the many side. |
| Tenant — ViewingRequest | viewing_requests.tenant_id | Foreign key on the many side. |
| ViewingSlot — ViewingRequest | viewing_requests.viewing_slot_id | Foreign key on the many side. |
| ViewingRequestStatus | viewing_requests.status | Enumeration values are enforced by a CHECK constraint. |
| fullName, startsAt, requestedAt | full_name, starts_at, requested_at | Attributes become snake_case columns. |
| Object identity | id PK in each table | Each table has a primary key. |

**A rule the ERD cannot express — and where it will be enforced:**

- BR-1: Only one active viewing request (Requested or Confirmed) is allowed per viewing slot. The API checks this rule, and the database enforces it using a partial unique index.
- BR-2: A viewing request can be cancelled only before the scheduled viewing starts. The application enforces this rule when processing cancellation.
