# AI Usage Log – DvG Projektarbeit (ShopEasy Returns)

**AI tool used:** Claude (Anthropic), via chat.
**How I use it:** as a tutor and sparring partner. The AI explains concepts and proposes
options; I make the decisions and type the code myself, so I understand every part.

## Share levels
- **Explained** – AI explained concepts; I did the work
- **Proposed** – AI suggested options; I chose or adapted them
- **Generated, reviewed** – AI produced it; I checked, understood and typed or adapted it
- **Generated** – AI produced it; I used it largely as it was

## Overview

| Date | Sprint | Step | AI share |
|---|---|---|---|
| 2026-10-28 | 1 | Review of to-be BPMN model | Proposed |
| 2026-10-28 | 1 | Reworked to-be BPMN (v2) | Generated, reviewed |
| 2026-10-28 | 2 | Understanding the assignment and lecture slides | Explained |
| 2026-10-28 | 2 | Tool choice and project setup (Git, venv) | Proposed |
| 2026-10-28 | 2 | Return status model and allowed transitions | Proposed |
| 2026-10-28 | 2 | Mock data (returns and orders) | Generated, reviewed |
| 2026-10-28 | 2 | Data models and status transitions (models.py) | Generated, reviewed |
| 2026-10-28 | 2 | Bruno test collection (12 requests) | Generated, reviewed |
| 2026-10-29 | 2 | REST client (client.py) | Generated, reviewed |
| 2026-10-29 | 2 | gRPC setup: proto contract and code generation | Proposed |
| 2026-10-29 | 2 | gRPC server (server.py) with decision rules | Generated, reviewed |
| 2026-10-29 | 2 | gRPC client (client.py) | Generated |
| 2026-10-29 | 2 | Messaging concepts and design (topic exchange, DLQ, ack/retry) | Proposed |
| 2026-10-29 | 2 | Messaging code (common.py, producer.py, status_updater.py, notification.py) | Generated, reviewed |
| 2026-10-29 | 2 | README (documentation) | Generated, reviewed |

## Entries

### 2026-10-28 – Sprint 1: Review of to-be BPMN model
- **Task:** Check my to-be model for errors; add the marketplace pool and the email
  channel (professor's feedback).
- **AI:** Listed BPMN errors (message events inside one pool, implicit parallel splits,
  wrong timer event) and content gaps (no borderline-case path, no timeouts, no refund payout).
- **Me:** Brought the model and the professor's feedback; reviewed the findings.
- **Learned:** Message flows only connect different pools; sequence flows with more than one
  outgoing path need an explicit gateway.

### 2026-10-28 – Sprint 1: Reworked to-be BPMN (v2)
- **Task:** Apply the fixes and extensions.
- **AI:** Generated the new BPMN file (Sprint_1_Soll_v2.bpmn) and explained every change.
- **Me:** Reviewed the result, checked it against the case, accepted the assumptions
  (14-day timeout, 300 EUR approval limit, 15-min polling).
- **Learned:** How marketplaces are integrated via API polling; why condition checks need a
  three-way decision (ACCEPT / REJECT / MANUAL_REVIEW).

### 2026-10-28 – Sprint 2: Understanding the assignment and lecture slides
- **Task:** Understand what Sprint 2 requires and what the lectures (04_1 Integration,
  04_2 EDA) contribute.
- **AI:** Summarised the assignment and slides; explained client/server, HTTP, REST, gRPC
  and messaging in plain terms.
- **Me:** Asked follow-up questions until I could explain each concept myself.
- **Learned:** Synchronous vs. asynchronous communication; loose vs. tight coupling;
  why each of the three components uses a different integration style.

### 2026-10-28 – Sprint 2: Tool choice and project setup
- **Task:** Choose language and tools; set up the repository.
- **AI:** Proposed Python with FastAPI, gRPC and RabbitMQ; explained Git (add, commit, push)
  and virtual environments.
- **Me:** Decided on Python; created the GitHub repository, cloned it, set up the venv
  and folder structure myself.
- **Learned:** Git's working folder / staging area / repository; why a venv isolates
  project libraries; requirements.txt for reproducibility.

### 2026-10-28 – Sprint 2: Return status model
- **Task:** Define the statuses a return can have and which changes are allowed.
- **AI:** Proposed 13 statuses with business situations and a transition table.
- **Me:** Reviewed each status against my BPMN model and approved the list.
- **Learned:** Difference between HTTP status codes and business statuses; why forbidden
  transitions should be rejected (409 Conflict).

### 2026-10-28 – Sprint 2: Mock data
- **Task:** Create example returns and orders for the REST API.
- **AI:** Explained the data structure field by field and provided six example returns
  and orders.
- **Me:** Typed the first return and order myself to learn the structure; added the rest;
  validated the file with `python3 -m json.tool`.
- **Learned:** JSON syntax rules; difference between a return and an order.

### 2026-10-28 – Sprint 2: Data models (models.py)
- **Task:** Describe returns, orders and status rules as Python models.
- **AI:** Explained classes, type hints, Enums and Pydantic validation; provided the model code.
- **Me:** Typed the code myself; tested it against the mock data and with an invalid status.
- **Learned:** How Pydantic validates data automatically; why a fixed list of statuses (Enum)
  and a transition table protect the API from invalid data.

### 2026-10-29 – Sprint 2: REST client (client.py)
- **Task:** Implement a client that queries the marketplace returns API, as required by the
  assignment.
- **AI:** Explained why a code client is needed in addition to Bruno (machine-to-machine
  integration, automatic error handling, reuse by the messaging consumer); explained
  `requests`, timeouts, exceptions (`raise` / `try/except`), classes with `__init__`/`self`
  and `if __name__ == "__main__"`; provided the code.
- **Me:** Asked why a client program is needed if Bruno already sends requests; pasted the
  code and reviewed it against the explanations; ran the demo scenario (poll NEW returns,
  load order, approve, forbidden change → 409, unknown return → 404) and tested the
  behaviour with the server stopped (clear error message instead of a crash).
- **Learned:** A test tool (Bruno) is for humans, an integration client is for programs and
  must handle errors itself; a central `_request` helper keeps timeout and error handling
  in one place; the client class can be reused by other programs (Program C).

### 2026-10-29 – Sprint 2: gRPC Article Condition Service (server)
- **Task:** Implement the condition check service from the professor's .proto file.
- **AI:** Explained RPC, gRPC vs. REST, the .proto contract (services, messages, field numbers,
  enums), code generation and gRPC status codes; proposed decision rules; provided server.py.
- **Me:** Asked where gRPC fits in our process until I could explain it (WMS scanner calls a
  central decision service; reused by batch, audit and later Camunda); approved the decision
  rules incl. DAMAGED -> MANUAL_REVIEW (possible warranty claim) and the confidence threshold;
  copied the proto, generated the code and ran the server.
- **Learned:** Contract-first development; why gRPC suits internal, frequent, strictly typed
  calls and REST suits external partners; rules as data (dict); all-or-nothing batch validation.

### 2026-10-29 – Sprint 2: gRPC client
- **Task:** Implement a client that demonstrates all scenarios and error cases.
- **AI:** Generated client.py at my request and explained how it works in general
  (channel, stub, deadline, RpcError) by comparing it with the REST client.
- **Me:** Decided to have this part generated because the client logic was too complex to
  type myself at this point; ran it and checked every scenario against the decision rules
  and the expected error codes (INVALID_ARGUMENT, NOT_FOUND, DEADLINE_EXCEEDED, UNAVAILABLE).
- **Learned:** A gRPC call looks like a local function call because of the generated stub;
  deadlines protect the client against a slow server.

### 2026-10-29 – Sprint 2: Status updates via messaging (RabbitMQ)
- **Task:** Producer and consumers for return status events via a message broker.
- **AI:** Explained broker, exchange, queue, binding, routing key, ack/reject/nack, dead-letter
  queue, at-least-once delivery and idempotency; proposed the design (topic exchange, one queue
  per consumer, business vs. technical errors); generated the four files one by one and
  explained each.
- **Me:** Asked who the consumers are in our business case and worked out examples (ERP,
  marketplace sync, notifications); chose two consumers to show publish-subscribe; started
  RabbitMQ in Docker; ran all tests (waiting messages without consumers, full return life
  cycle, duplicate, dead-letter cases, retry while the API was down).
- **Learned:** Messaging decouples sender and receiver in time and space; acknowledge only
  after successful processing; retry technical errors, dead-letter business errors; each
  consumer must handle duplicates itself.
### 2026-12-01 – Sprint 4: Extensions for the workflow
- **Task:** Make the services usable from the Camunda workflow (repository `shopeasy-workflow`).
- **AI:** Generated `POST /returns` (idempotent), the `channel` field, test returns 00470/00471,
  customer emails for all relevant statuses via SMTP, and Mailpit in `compose.yaml`.
- **Me:** Decided that email returns are registered in the central return record and that the
  customer must be informed about denial, label and expiry; tested everything end to end.
- Details: `shopeasy-workflow/docs/AI_LOG.md`.
