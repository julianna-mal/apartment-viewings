# Lab 4 — Architecture

The model is defined in [workspace.dsl](workspace.dsl).
Both diagrams are exported from the same Structurizr DSL model.

## System context view

![System context view](context.svg)

## Container view

![Container view](containers.svg)

| Container | Technology | What it is responsible for |
|---|---|---|
| **Web App** | HTML, JavaScript | Displays apartments, available viewing slots and viewing requests. |
| **API** | Python | Processes requests, validates business rules and manages state transitions. |
| **Database** | SQLite | Stores tenants, landlords, apartments, viewing slots and viewing requests. |

## ADR-001 — Prevent double bookings using database constraints

**Status:** Accepted

**Context.** Two tenants may request the same viewing slot at nearly the same time. Business rule BR-1 requires that only one active viewing request exists per slot.

**Decision.** The API checks slot availability inside a database transaction. SQLite uses a partial unique index to prevent multiple active requests for the same viewing slot.

**Consequences.**

- Positive: Prevents double bookings even when requests arrive concurrently.
- Positive: Keeps viewing data consistent and persistent.
- Negative: SQLite allows only one writer at a time, which may limit performance under heavy load.

**Alternatives that were rejected.** Checking availability only in the application was rejected because concurrent requests could pass the same availability check before either request is saved.
