# Lab 5 — Build and check

## What was built

UC2 **Request Viewing** was implemented from a local JSON/HTTP API call down to an SQLite database: a Tenant can obtain available future ViewingSlots and submit a ViewingRequest, which is checked and stored with status Requested.

| File | What it is | Model it follows |
|---|---|---|
| `src/db.py` | SQLite schema, business constraints and demo records | Lab 2 ERD; Lab 4 ADR |
| `src/viewings.py` | Request Viewing operation, availability checks and transitions | Lab 1 UC2 and business rules; Lab 3 state machine |
| `src/api.py` | HTTP endpoints and JSON responses | Lab 3 sequence diagram; Lab 4 API container |
| `tests/test_viewings.py` | Domain tests for success, refusals, state transitions, persistence and concurrent requests | Labs 1–3; Lab 4 ADR |
| `tests/test_api.py` | HTTP tests with a temporary SQLite database and server restart | Lab 3 sequence diagram |

## Python 3.9.6 or later

Requirements: Python 3.10 or later. All dependencies come from the Python standard library. Run the following commands from the repository root on macOS or Linux.

Start the API:

```bash
python3 -m src.api
```

It listens at `http://127.0.0.1:8000` and creates `apartment_viewings.sqlite3` if it does not exist. The initial data includes two tenants, a landlord, a published apartment with two future slots and one past slot, a published apartment without slots, and an unpublished apartment. Example commands below assume a fresh demo database and an unused slot 1.

Run the automated tests in a second terminal:

```bash
python3 -m unittest discover -s tests -v
```

The implementation was tested during preparation: **15 tests passed**. Tests use an isolated temporary database, not the demo database.

### Main success scenario

Get the available viewing slots for apartment 1:

```bash
curl -i http://127.0.0.1:8000/apartments/1/slots
```

Expected: HTTP 200 and a JSON list of future available slots (initially IDs 1 and 3).

Create a ViewingRequest:

```bash
curl -i -X POST http://127.0.0.1:8000/viewing-requests \
  -H 'Content-Type: application/json' \
  -d '{"tenant_id":1,"viewing_slot_id":1}'
```

Example response (HTTP 201 Created; the actual timestamp depends on when the request is made):

```json
{
  "id": 1,
  "tenant_id": 1,
  "viewing_slot_id": 1,
  "requested_at": "2026-12-19T18:00:00.000000+00:00",
  "status": "Requested"
}
```

### Extension 4a — occupied slot

A second tenant attempts to request the same slot:

```bash
curl -i -X POST http://127.0.0.1:8000/viewing-requests \
  -H 'Content-Type: application/json' \
  -d '{"tenant_id":2,"viewing_slot_id":1}'
```

HTTP 409 Conflict:

```json
{"error":"Viewing slot is no longer available"}
```

No second ViewingRequest is inserted.

### Extension 4b — past slot

```bash
curl -i -X POST http://127.0.0.1:8000/viewing-requests \
  -H 'Content-Type: application/json' \
  -d '{"tenant_id":1,"viewing_slot_id":2}'
```

HTTP 422; the response is `{"error":"Viewing slot must be in the future"}`. No request is inserted.

### Extension 2a — no available slots

```bash
curl -i http://127.0.0.1:8000/apartments/2/slots
```

HTTP 200 with an empty JSON array, `[]`.

### Persistence check

Stop the server with Ctrl+C and start it again using the same command and database path. In another terminal run:

```bash
curl -i http://127.0.0.1:8000/viewing-requests/1
```

HTTP 200 returns the previously created request with its original ID, status and timestamp. The automatic HTTP test also checks this behavior after restarting the server.

## The state machine in the code

The transition table in `src/viewings.py` is the single place where allowed transitions between existing states and their guards are defined. The initial state Requested is set only by `request_viewing()` after validation. The `transition()` method looks up the table entry, checks the guard, makes the local calendar change when applicable, and stores the new status in the same transaction. Missing transitions are refused with HTTP 409; failed time guards are refused with HTTP 422.

```python
TRANSITIONS = {
    ("Requested", "confirm"): ("Confirmed", "before_start"),
    ("Requested", "rejectViewing"): ("Rejected", "always"),
    ("Requested", "cancel"): ("Cancelled", "before_start"),
    ("Confirmed", "cancel"): ("Cancelled", "before_start"),
    ("Confirmed", "complete"): ("Completed", "after_end"),
}
```

The tests cover TC1–TC4 from Lab 3, the confirmation time guard and removal of a local calendar record on cancellation. The terminal states Rejected, Cancelled and Completed have no outgoing transitions.

## Code against the models

Each row compares one thing in the models with the code. **Convergence** — the code is as designed.
**Divergence** — the code has something the models do not. **Absence** — the models have something the code does not.
Every difference has a decision: fix the code, fix the model, or accept it with a reason.

| # | In the models | In the code | Verdict | Decision |
|---|---|---|---|---|
| 1 | Lab 1 UC2: submit a request for a selected slot and receive its ID and status | `request_viewing()` stores a ViewingRequest and the API returns HTTP 201 with its ID and status | Convergence | Keep |
| 2 | Lab 1 extensions 2a, 4a, 4b: no slots, occupied slot, past slot | Empty list (200), occupied slot (409) and past slot (422); errors do not insert requests | Convergence | Keep; covered by tests |
| 3 | Lab 2 ERD: tenants, landlords, apartments, viewing_slots and viewing_requests with their foreign keys | The five tables, mapped attributes and foreign keys are created in `db.py` | Convergence | Keep |
| 4 | Lab 2 BR-1: at most one active ViewingRequest per ViewingSlot | Partial unique index on viewing_slot_id for Requested and Confirmed | Convergence | Keep |
| 5 | Lab 3 sequence: GET /apartments/{id}/slots and POST /viewing-requests | Both endpoints use the service and SQLite; return 200, 201, 409 or 422 in the modeled scenarios | Convergence | Keep |
| 6 | Lab 3 life cycle: Requested, Confirmed, Rejected, Cancelled, Completed | `TRANSITIONS` and `transition()` enforce the five statuses and their time guards | Convergence | Keep; tests check allowed and refused transitions |
| 7 | Lab 4 ADR: enforce uniqueness in a transaction and with a database constraint | BEGIN IMMEDIATE and the partial unique index prevent competing requests for the same slot | Convergence | Keep; concurrent-request test passes |
| 8 | Lab 3 sequence does not include a read-by-ID operation | GET /viewing-requests/{id} reads a stored request | Divergence | Accept: useful for checking persistence after restart |
| 9 | Lab 4 C4: HTML/JS Web App, API and Database | Python API and SQLite are implemented; curl stands in for the Web App | Absence | Accept: Lab 5 requires the core use case, not a frontend |
| 10 | Lab 4 C4: external Calendar Service via HTTPS; Lab 3 confirm/cancel effects | Local calendar_events table stores and removes simulated calendar records; no HTTPS request is sent | Absence / Divergence | Accept for the local prototype; integrate the real calendar service later |
| 11 | Lab 1 Tenant is registered; Landlord manages their own apartment | Demo tenants and landlords exist, but no sign-in, role checks or ownership checks on HTTP endpoints | Absence | Accept for a localhost-only prototype; do not deploy publicly without authentication and authorization |
| 12 | Lab 1 also models publishing apartments and browsing listings | Sample apartments are seeded; public listing creation and browsing endpoints are not implemented | Absence | Accept: the implemented slice focuses on UC2 |

**What the comparison showed.** The core Request Viewing flow, domain names, database relations, guarded transitions and slot-conflict constraint agree with the models. The prototype deliberately leaves out the browser interface, production authentication and actual external calendar integration, so the differences are recorded rather than treating those features as implemented. The tests demonstrate persistence, rejection of invalid requests and protection against double booking of the same ViewingSlot.

## Actual execution results

Test date: 19.12.2026
Environment: macOS, Python 3.9.6, SQLite.

| Check | Actual result |
|---|---|
| Automated tests | 15/15 passed in 1.669 seconds |
| Available viewing slots | 200 OK |
| Request creation | 201 Created |
| Duplicate booking | 409 Conflict |
| Past viewing slot | 422 Unprocessable Entity |
| Persistence after server restart | 200 OK, request ID 1, status Requested |

All automated tests and manual API checks were successful.
The viewing request remained stored after restarting the server.
