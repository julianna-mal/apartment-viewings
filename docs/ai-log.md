# AI log

## Lab 1 — 19.12.2026

| Field | Content |
|---|---|
| **Tool** | ChatGPT |
| **What I asked** | Help with the system description, business rules, PlantUML diagram and use case specification for Apartment Viewings. |
| **What I accepted** | Suggested actors, use cases, viewing request states and business rules. I rendered the diagram using PlantUML and checked its display on GitHub. |
| **What I rejected, and why** | The initial suggestion to use BeautyBook because my selected variant is Apartment Viewings. |

AI assisted with drafting the models and their descriptions. I edited the starter files, published them and checked the result on GitHub.

## Lab 2 — 19.12.2026

| Field | Content |
|---|---|
| **Tool** | ChatGPT |
| **What I asked** | Help with the class diagram, ERD and their mapping based on Lab 1. |
| **What I accepted** | Five domain classes, their attributes, relationships, status enumeration and corresponding database tables. |
| **What I rejected, and why** | A direct apartment_id in viewing_requests was not used because the apartment can already be identified through the viewing slot. |

AI assisted with drafting the models. I added them to the repository and checked their rendering on GitHub.

## Lab 3 — 19.12.2026

| Field | Content |
|---|---|
| **Tool** | ChatGPT |
| **What I asked** | Help with the sequence diagram, state machine and state-event table for Request Viewing. |
| **What I accepted** | Five request states, guarded transitions, alternative scenarios and suggested test cases. |
| **What I rejected, and why** | Allowing confirmation after cancellation was rejected because a cancelled request is a final state. |

AI assisted with drafting the behavioral models. I added the diagrams to GitHub and checked their rendering.

## Lab 4 — 19.12.2026

| Field | Content |
|---|---|
| **Tool** | ChatGPT |
| **What I asked** | Help with the Structurizr DSL model and architecture decision record. |
| **What I accepted** | Web App, Python API, SQLite Database and external Calendar Service. |
| **What I rejected, and why** | Application-only availability checks were not selected because concurrent requests could cause double bookings. |

AI assisted with drafting the architecture and ADR. I rendered the model using Structurizr Playground and uploaded the exported diagrams.

## Lab 5 — 19.12.2026

| Field | Content |
|---|---|
| **Tool** | ChatGPT |
| **What I asked** | Implement the Request Viewing use case using Python and SQLite, prepare automated tests and compare the code with the models. |
| **What I accepted** | The API implementation, database schema, transition table and automated tests. |
| **What I rejected, and why** | Full frontend and real calendar integration were left outside the prototype scope to focus on the main use case. |

AI generated the implementation, tests and draft documentation. I uploaded the files to GitHub, ran all 15 tests on my Mac and manually checked request creation, error handling and persistence after restarting the server.
