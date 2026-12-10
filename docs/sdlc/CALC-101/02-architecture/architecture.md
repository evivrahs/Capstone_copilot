---
story_id: CALC-101
title: "Basic Calculator with Percentage and Memory"
phase: architecture
status: Approved
version: "1.2"
inputs:
  - "01-requirements/requirements.md v1.1 (Approved)"
  - "02-architecture/architecture.md v1.1 (Approved; prior revision)"
  - "03-design-review/design-review.md v1.0 (Draft; DR-3)"
prepared_by: architect
open_questions: 4
revision_of: "02-architecture/architecture.md v1.1 (Approved)"
review_findings_addressed: "DR-3 from Draft design-review v1.0; requirements v1.1 corrects DR-1 and DR-2 provenance"
approved_by: Vivek Sharma
approved_on: 2026-12-10
tools_used_source: "tool-usage log"
tools_used:
    - by: orchestrator
        tool: run_in_terminal
        calls: 6
        used_for: "python scripts/tool_usage.py, python scripts/trace_check.py, python scripts/sdlc_status.py"
    - by: orchestrator
        tool: read_file
        calls: 14
        used_for: ".github/skills/architecture/SKILL.md, .github/instructions/sdlc-artifacts.instructions.md, docs/sdlc/CALC-101/01-requirements/requirements.md, docs/sdlc/CALC-101/03-design-review/design-review.md, docs/sdlc/CALC-101/02-architecture/architecture.md (+6 more)"
    - by: orchestrator
        tool: apply_patch
        calls: 4
    - by: orchestrator
        tool: get_errors
        calls: 2
    - by: orchestrator
        tool: runSubagent
        calls: 1
---

# Architecture: CALC-101 — Basic Calculator with Percentage and Memory

## Revision summary

This approved v1.2 reopens approved architecture v1.1 against requirements v1.1 (Approved) and addresses DR-3 from the user-directed Draft design-review v1.0. Requirements v1.1 fixes the stale approval narrative identified by DR-1 and accurately records that percentage conversion comes from the approved v1.0 requirements baseline, not a separate chat answer, addressing DR-2. Calculator behavior is unchanged. This approved architecture establishes browser-session cookie identity shared across tabs and a 30-minute server-side idle expiry with lazy cleanup as architecture decisions, not product requirements. All four product OQs and proposed assumption A-1 remain open.

## Context and constraints

- The approved requirement baseline is CALC-101 requirements v1.1, approved by Vivek Sharma on 2026-12-10. It preserves the v1.0 calculator behavior: web application, one operation at a time, direct percentage-to-decimal conversion, and memory that does not survive an application restart.
- The requirements describe addition, subtraction, multiplication and division, a displayed result, and temporary memory. They do not specify numeric syntax, precision/rounding, browser/accessibility/performance targets, or whether memory-add replaces or accumulates (OQ-1 to OQ-4).
- FR-6 and AC-9/AC-10 derive from proposed assumption A-1, not a confirmed user answer. The architecture keeps visible error feedback as a proposal pending product-owner confirmation.
- The repository's `shop/README.md` documents Python 3.10+, standard-library-only WSGI served by `wsgiref`, server-rendered HTML, local-only execution, and `unittest` with in-process WSGI calls. `shop/web.py`, `shop/service.py`, `shop/views.py`, and `shop/tests/` demonstrate thin routing, logic outside handlers, escaped HTML, typed failures, request-metadata logging, and acceptance tests. `shop/store.py` and SQLite are specific to persisted orders and are not needed for this calculator.
- The pipeline config restricts implementation code to `shop/`. Keep calculator code isolated in a new `shop/calculator/` package and its tests in `shop/tests/`; expose a separate `python -m shop.calculator` entry point so the existing order application remains unchanged. Do not reuse the order service, model, or database.
- Repository inspection found no CALC-101 application code or existing architecture artifact. This is a proposed design, not an implementation or a claim that the behavior has been verified.
- Requirements v1.1 corrects the stale Draft wording identified by DR-1 and distinguishes the approved-baseline provenance of percentage semantics from a standalone chat clarification, addressing DR-2. No requirements behavior changed. The prior architecture v1.1 used requirements v1.0; this revision uses v1.1 as the current input.

## Architecture overview

Use a small, standard-library Python WSGI application with server-rendered HTML. Keep request parsing and response mapping in the web component, calculation and memory rules in a calculator service, volatile session state in a dedicated session store, and escaping/rendering in views. There is no database, external service, or client-side persistence. Each calculation applies exactly one selected arithmetic operation to two operands; a percentage action converts one entered value by dividing by 100. C-1 resolves the cookie before handling every calculator request. Every GET emits the resolved session cookie, and every POST that creates or replaces a missing, malformed, unknown, or expired session emits its new cookie in that same response.

**Approved architecture decision:** one browser-session cookie is shared across same-origin tabs in a browser cookie jar. A server-side session expires after 30 minutes idle; expired records are removed lazily on each session lookup. These defaults address DR-3 but are not product requirements or answers to product OQs.

```mermaid
flowchart LR
    Browser[User browser] -->|HTTP forms| Web
    subgraph calc[shop/calculator package]
        Web[C-1 WSGI app]
        Views[C-2 HTML views]
        Service[C-3 Calculator service]
        Model[C-4 Session state model]
        Sessions[C-5 Volatile session store]
        Web --> Service
        Web --> Views
        Service --> Model
        Service --> Sessions
        Views --> Model
    end
    Sessions -->|process memory only| Volatile[(In-memory session map)]
```

## Components

| ID | Component | Responsibility | Requirements |
|---|---|---|---|
| C-1 | Calculator WSGI app | Own calculator routes, parse bounded UTF-8 form input, resolve the caller session before route handling, issue `Set-Cookie` on every GET and whenever a POST creates/replaces a session, invoke C-3, render responses, map failures, and emit safe request logs. Provide the independent local entry point. | FR-1 to FR-6; NFR-1; AC-1 to AC-10 |
| C-2 | HTML views | Render calculator display, two operand fields and one operator control, percentage and memory actions, and accessible inline feedback. Escape every dynamic value for HTML output; no dynamic values in scripts, styles, or URLs. | FR-1 to FR-6; AC-1 to AC-10 |
| C-3 | Calculator service | Implement each of the four binary operations on two submitted operands, direct percentage conversion, and the memory API. Validate inputs and translate expected failures into typed domain errors. No HTTP, HTML, or persistence dependencies. | FR-1 to FR-6; BR-1 to BR-3; AC-1 to AC-10 |
| C-4 | Calculator session state | Represent the current display, optional memory value, and server-side last-activity timestamp. Operand and operator values belong to the current request; no pending operation is retained. | FR-1 to FR-5; BR-1; BR-3; AC-1 to AC-8 |
| C-5 | Volatile session store | Map opaque random tokens to C-4 state in process memory. Create blank state for new identities, refresh activity on access, expire after the proposed 30-minute idle period, remove expired entries lazily on each lookup, and discard all state on process restart. Never serialize calculator values. | FR-3 to FR-5; BR-3; AC-7, AC-8 |

The calculator package is isolated from the order application even though it follows its WSGI/view/service/test conventions. The order SQLite database is not a suitable memory store because it would violate BR-3.

## Interfaces and data

| ID | Interface | Contract | Errors |
|---|---|---|---|
| IF-1 | `GET /calculator` | Resolve a valid, unexpired session or create a blank one. Return `Set-Cookie` on every GET with the resolved opaque identifier. Missing, malformed, unknown, or expired cookies are replaced with a fresh identifier and state. Cookie attributes and expiry policy are defined below. | Unexpected internal failure: generic 500 response. |
| IF-2 | `POST /calculator/operate` | Resolve/create the session before form validation. Binary arithmetic submits `operand_a`, `operand_b`, and exactly one of `add`, `subtract`, `multiply`, or `divide`; percent submits one value and performs direct conversion. Missing, malformed, unknown, or expired cookies create blank state and the new cookie is returned in this same response; handle the submitted operation against that state. | Invalid/missing/duplicate fields, unsupported operator, and division by zero are safe request/domain errors. Visible feedback remains conditional on A-1. Unexpected failure: generic 500. |
| IF-3 | `POST /calculator/memory/add` | Resolve/create the session before handling the action. Apply memory-add to the current display; if this POST creates/replaces a session, return its new cookie in that response. Whether repeated adds replace or accumulate remains unresolved by OQ-1. | No current display or invalid display: do not mutate memory; exact behavior depends on OQ-2 and A-1. |
| IF-4 | `POST /calculator/memory/recall` | Resolve/create the session before handling the action. Recall only from that session; newly created state has no prior memory. Return a cookie in the same response if the POST creates/replaces a session. | Empty-memory presentation is unspecified; it must not return another session's or a cleared value. |
| IF-5 | `POST /calculator/memory/clear` | Resolve/create the session before handling the action. Clear only that session's memory; return a cookie in the same response if the POST creates/replaces a session. | Idempotent clear is recommended; empty-memory feedback wording is unspecified. |
| IF-6 | Python service API | `CalculatorService.operate(session_state, operator, operand_a, operand_b)`, `percent(session_state, value)`, `memory_add(session_state)`, `memory_recall(session_state)`, and `memory_clear(session_state)`. Service methods return updated state or raise typed calculator errors; exact public signatures may follow implementation conventions. | Typed invalid-input, unsupported-operation, division-by-zero, and empty-memory errors as applicable; no raw request data in exception messages or logs. |
| IF-7 | C-1 to C-5 session-store API | Resolve an optional cookie token using an injected clock. Missing, malformed, unknown, or expired tokens create a fresh random token and blank state. Each lookup lazily removes records idle for at least 30 minutes, then refreshes `last_activity` for a resolved record. Return whether identity was created/replaced so C-1 can emit `Set-Cookie`. | Store failure: generic 500. Invalid client token is treated as absent and is neither exposed nor logged. |

### State model and storage

`CalculatorSession` is an in-memory record with:

| Field | Meaning |
|---|---|
| `display_value` | Current displayed numeric value or an empty/uninitialized state. |
| `memory_value` | Optional value held by the session's memory action. |
| `last_activity` | Server-side timestamp refreshed whenever a routed calculator request resolves this session; used only for idle expiry. |

For binary arithmetic, `operand_a`, `operand_b`, and `operator` are request fields, not session fields. Each submit is a complete operation; the session retains no pending operand or operator. C-5 maps an opaque, cryptographically random token to each record; no calculator value is encoded in the token or cookie. The proposed cookie is browser-session scoped (no `Expires` or `Max-Age`). Records expire after 30 minutes without a request; at the next lookup, C-5 removes all expired records before resolving the presented token. An expired token is treated as absent and replaced with fresh blank state. This is lazy cleanup and requires no background worker; a process restart recreates an empty map. The implementation must select a numeric representation and enforce input bounds after OQ-2/OQ-3 are answered. Decimal-oriented arithmetic is recommended, not a confirmed precision or rounding contract.

## Key flows

### One arithmetic operation

```mermaid
sequenceDiagram
    participant B as Browser
    participant W as C-1 WSGI app
    participant S as C-3 Calculator service
    participant M as C-5 Session store
    participant V as C-2 HTML views
    B->>W: POST /calculator/operate (session cookie, operand_a, operand_b, operator)
    W->>M: load session state
    M-->>W: C-4 state
    W->>S: validate and evaluate exactly one operation from this request
    alt valid operands and supported operation
        S->>S: calculate result
        S-->>W: updated display
        W->>V: render updated state
        V-->>B: 200 HTML with result
    else invalid input or division by zero
        S-->>W: typed error (candidate A-1 behavior)
        W->>V: render safe feedback without mutating result or memory
        V-->>B: visible error page/state (pending confirmation)
    end
```

No expression string is accepted or evaluated. The web contract supplies `operand_a`, `operand_b`, and one operator per arithmetic action. These request values are not stored as pending session state, so a later submission cannot continue the prior operation. For a percentage action, C-3 computes the percentage value divided by 100; it does not accept a base amount.

### Session memory

1. The browser sends a memory action with its opaque session cookie.
2. C-1 resolves only that session's state through C-5; missing, malformed, unknown, or expired identifiers receive a new empty session and the POST response includes its replacement cookie.
3. Memory-add reads the displayed value and invokes the C-3 memory operation. The replace-versus-accumulate rule remains blocked on OQ-1.
4. Recall copies the stored value into the display without deleting it. Clear deletes the stored value. Recalling after clear cannot return the former value, satisfying AC-8.
5. Same-origin tabs in the same browser cookie jar share a browser-session cookie and therefore share state under the proposed identity scope; distinct cookie jars isolate state. A session is invalid after 30 idle minutes. Each subsequent lookup purges expired records; an application restart starts with an empty map and cannot restore prior memory. Both identity scope and timeout are pending approval.

## Security, privacy, and validation

- Bind the local development server to `127.0.0.1` by default, matching `shop/__main__.py`; do not present `wsgiref` as production-ready. Deployment requirements are not supplied.
- Use a cryptographically random opaque session token in an `HttpOnly`, `SameSite=Lax`, `Path=/` cookie; set `Secure` when served over HTTPS and omit it for local HTTP. Do not set `Domain`, `Expires`, or `Max-Age`, making it a browser-session cookie. Emit `Set-Cookie` on every GET and on the same response for any POST that creates/replaces a missing, malformed, unknown, or expired session. Do not put operands, results, display, or memory values in the cookie or URL. Cookie/session identity is not authentication.
- Treat missing, malformed, unknown, and expired tokens as absent and replace them with a fresh identity. Validate token shape/length; never expose or log token values. Apply a request-body size limit, strict UTF-8 decoding, duplicate-field rejection, an allowed-operation allowlist, and numeric bounds once formats and limits are decided. Server-side validation remains authoritative; HTML input hints are not a security boundary.
- Use fixed HTML templates and escape every dynamic value with the same output-escaping discipline as `shop/views.py`. Prefer forms and server-rendered pages with no JavaScript; apply restrictive security headers consistent with the existing app. If a later implementation adds scripts, revisit CSP rather than silently relaxing it.
- Do not log request bodies, operands, displayed values, memory values, or session tokens. Log only method, route template, status, duration, and safe error category. Avoid exception text that may contain submitted values.
- No database, file persistence, third-party network calls, real authentication, or personal data are needed for this story. Session state is transient calculator data, not durable storage.

## Errors, observability, and operations

| Situation | Detection / handling | User-visible behavior |
|---|---|---|
| Missing, malformed, unknown, or expired cookie | Resolve before handling the routed request; create blank state and include replacement `Set-Cookie` in the same response. | Continue the request using fresh state; old or inaccessible memory is not restored. |
| Idle session expiry | On each session lookup, remove every record idle for at least 30 minutes; treat the requested expired token as absent. | Fresh blank calculator state and replacement cookie. |
| Invalid/missing input | C-3 typed validation error after C-1 parses request; leave session display and memory unchanged. | A-1 proposes visible UI feedback; exact message, status, and whether a result is shown require confirmation. |
| Division by zero | C-3 detects zero divisor before mutating session state. | A-1 proposes visible UI feedback; exact message and result behavior require confirmation. |
| Unsupported operator or malformed request | C-1 allowlist/form parser returns a client error; do not call calculation with untrusted operator data. | Safe generic invalid-request feedback. This is a transport/security behavior, not a confirmed product message. |
| Empty memory recall | C-3 reports empty memory; must not produce an old/cleared value. | Presentation is unspecified; resolve during design/implementation without contradicting AC-8. |
| Unexpected exception | C-1 catches at the WSGI boundary, records exception type and route without request values, and returns a generic 500 page. | Generic retry-later message; no stack trace or submitted values in the response. |
| Application restart | C-5's process-local map is recreated empty. | No previous memory is available, as required by BR-3. |

Operational shape follows the local app conventions: `python -m shop.calculator` starts the calculator independently, defaulting to loopback; a configurable port may follow the existing CLI pattern. Tests call the WSGI callable in process and need no server or network. Standard logging records one metadata-only line per request. The proposed 30-minute idle threshold makes sessions logically expired at the boundary; expired records are physically removed on the next session lookup, with no background cleanup worker. A process receiving no calculator requests will retain expired map entries until another lookup or restart; this is a known limitation of lazy cleanup, not a memory-reclamation deadline. No database, migrations, backup, or restore process is applicable. Rollback consists of removing the independent calculator package/entry point; it does not alter the order database or existing shop routes.

## Non-functional design

| Requirement | Design response |
|---|---|
| NFR-1 | No measurable browser, accessibility, or performance targets are specified. OQ-4 must be answered before baselining or claiming compliance. Keep HTML semantic and controls labeled, but do not claim a conformance level or latency target. |
| Design note (not a requirement) | A small in-process WSGI app and volatile dictionary avoid database and network dependencies. This is an architectural simplicity choice, not a measured performance guarantee. |

## Decisions

| ID | Decision | Options and trade-offs | Rationale / status |
|---|---|---|---|
| DD-1 | Use a separate standard-library WSGI calculator package with server-rendered HTML and an independent module entry point. | Reuse the existing order app/routes (tighter coupling); separate calculator WSGI app (one extra entry point, clear boundaries); introduce a framework (dependency and deployment overhead). | Selected architecture direction based on `shop/README.md`, `shop/web.py`, and `shop/__main__.py`; no new dependency and no changes to order behavior. Deployment remains local-only. |
| DD-2 | Evaluate exactly one binary operation at a time; percentage is direct value divided by 100. | Expression parser with precedence is explicitly out of scope; direct percent-of-base would conflict with CL-2. | Confirmed by CL-2/CL-3 and BR-1/BR-2. |
| DD-3 | Keep display and memory in volatile server process state, isolated by an opaque token; persist nothing. | SQLite/file persistence conflicts with BR-3; browser storage puts values client-side; process-global singleton state risks cross-session leakage. | Server-side volatility is required by CL-5/BR-3. Token isolation and restart clearing preserve temporary memory without client-side calculator values. |
| DD-4 | Keep input parsing, arithmetic, session memory, views, and HTTP handling in separate components; test service logic without HTTP and route flows through WSGI. | Put rules in route handlers (harder to test); use layered service and views (small additional modules). | Follows repository's `shop/service.py`, `shop/views.py`, and in-process acceptance-test pattern. |
| DD-5 | Use a decimal-oriented numeric representation as the implementation default recommendation, with input grammar and precision/rounding/display policy left undecided. | Binary float is simple but may expose representation artifacts; decimal arithmetic better matches ordinary decimal input but still requires precision/rounding rules. | Proposed only. OQ-2 and OQ-3 must be resolved before treating parsing, range, rounding, or display as a contract. |
| DD-6 | Use standard-library `unittest`, with isolated service tests and in-process WSGI acceptance tests under `shop/tests/`. | Add another framework (dependency); top-level `tests/` (outside implementation write scope); reuse `shop/tests/` convention. | Selected to match `shop/README.md` and `shop/tests/test_acceptance.py`, and remain within pipeline implementation scope. |
| DD-7 | Treat visible UI errors for invalid input and division by zero as pending A-1, not a confirmed requirement. | Show inline feedback; show a separate error page; reject silently. | The requirements' proposed assumption favors visible feedback, but the owner must confirm presentation and whether an invalid result is displayed. No option is promoted to approved product behavior here. |
| DD-8 | Use a browser-session cookie shared across same-origin tabs in one browser cookie jar, with a 30-minute server-side idle expiry and lazy cleanup on every session lookup. | Per-tab identity needs another identity mechanism; no expiry can retain abandoned records indefinitely; a background sweeper adds lifecycle complexity. | Approved as an architecture decision in v1.2, not a product requirement. Cookie has no `Expires`/`Max-Age`; records are rejected at 30 idle minutes and removed on the next lookup. |

## Test approach

Use pure service tests for arithmetic/state transitions and in-process WSGI acceptance tests for forms, cookie behavior, isolation, expiry, response rendering, and failure mapping. Inject a clock into C-5 so the idle-expiry boundary is deterministic. Use a fresh store/app instance to demonstrate restart behavior. No test needs a listening socket. Tests for OQ-1 through OQ-4 and A-1 must not encode an unresolved product choice as approved behavior.

| AC | Test level and evidence |
|---|---|
| AC-1 | Service unit test and WSGI acceptance test: submit `operand_a=12`, `operand_b=8`, and `operator=add`; assert displayed result is 20. |
| AC-2 | Service unit test and WSGI acceptance test: submit `operand_a=12`, `operand_b=8`, and `operator=subtract`; assert displayed result is 4. |
| AC-3 | Service unit test and WSGI acceptance test: submit `operand_a=12`, `operand_b=8`, and `operator=multiply`; assert displayed result is 96. |
| AC-4 | Service unit test and WSGI acceptance test: submit `operand_a=12`, `operand_b=4`, and `operator=divide`; assert displayed result is 3. |
| AC-5 | Service unit test and WSGI acceptance test: convert 20 percent; assert displayed decimal equivalent is 0.2, not a percentage of another operand. |
| AC-6 | WSGI acceptance test: submit exactly `operand_a`, `operand_b`, and one operator and assert the result reflects only that operation. Submit expression-shaped or additional operator/operand fields and assert they are not evaluated with precedence; exact rejection/display behavior is a design detail, not specified by the AC. |
| AC-7 | WSGI acceptance test with a fresh session: set display to 9, invoke memory-add, calculate another value, then recall; assert display returns to 9. The setup avoids repeated-add ambiguity; test OQ-1 separately after clarified. |
| AC-8 | WSGI acceptance test: store a value, clear memory, then recall; assert the former value is not returned. Assert any empty-memory response does not mutate the display to the old value; exact empty-state presentation remains unspecified. |
| AC-9 | Conditional test for proposed A-1: submit an input classified invalid after OQ-2; if A-1 is confirmed, assert visible feedback and unchanged calculation state. Until confirmation, record as a pending acceptance expectation, not a pass. |
| AC-10 | Conditional test for proposed A-1: divide a nonzero numeric operand by zero; if A-1 is confirmed, assert visible feedback and unchanged calculation state. Until confirmation, record as a pending acceptance expectation, not a pass. |

Additional session-lifecycle tests required to close DR-3:

| Test | Level and evidence |
|---|---|
| Two-session isolation | WSGI: use two distinct cookie jars/tokens, write different display and memory values in each, and assert each can only recall its own values. |
| Missing/malformed cookie issuance | WSGI: GET without a cookie returns `Set-Cookie`; POST an operation with missing and malformed cookies separately and assert each response issues a fresh opaque cookie and handles the operation against blank state. Assert `HttpOnly`, `SameSite=Lax`, `Path=/`, no expiry attributes or calculator values, and `Secure` only when HTTPS is used. |
| Idle expiry and cleanup | Fake-clock WSGI/store test: retain state before 30 minutes; at the 30-minute boundary, use the old token and assert a fresh token, blank state, and removal of the expired record. Assert an unrelated expired record is also purged on that lookup. |
| Process restart | Populate a store, construct a fresh store/app as a process restart would, and present the old cookie; assert prior display/memory is absent, a fresh cookie is issued, and no durable state is read. |

## Work outline

| ID | Work item | Components | Dependencies |
|---|---|---|---|
| T-1 | Confirm OQ-1 to OQ-4 and A-1 disposition; obtain explicit approval for DD-8 session-scope and expiry defaults before architecture baseline. | C-1 to C-5 | Product-owner decisions and architecture approval; no code dependency |
| T-2 | Add calculator state model and pure service for single-step arithmetic, percentage conversion, input validation, and memory actions. | C-3, C-4 | T-1 for input, numeric, rounding, and memory semantics |
| T-3 | Add opaque cookie resolution and volatile session map, including POST cookie issuance, approved browser-session scope, 30-minute idle expiry, lazy cleanup, and restart-clears-state behavior. | C-1, C-4, C-5 | DD-8 approval; T-2 state model |
| T-4 | Add calculator WSGI routes, safe server-rendered controls/views, HTTP error mapping, and independent local module entry point. | C-1, C-2 | T-2, T-3; A-1 confirmation for final user-facing error behavior |
| T-5 | Add service/WSGI tests mapping AC-1 to AC-10 and the four required session-lifecycle cases; run focused and full shop unittest suite. | C-1 to C-5 | T-2 to T-4; resolve pending behaviors for final assertions |

## Risks and assumptions

| ID | Type | Description / treatment |
|---|---|---|
| A-1 | Proposed requirement assumption | Invalid input and division-by-zero errors should have visible UI feedback. This is explicitly unconfirmed; owner must confirm what is shown and whether an invalid result is displayed. AC-9/AC-10 remain conditional. |
| AA-1 | Approved architecture decision | A browser-session cookie is shared across same-origin tabs in one browser cookie jar, so tabs share state; distinct profiles/cookie jars isolate. This is not a product requirement clarification. |
| AA-2 | Approved architecture decision | Server expires sessions after 30 minutes idle and lazily removes expired records during each lookup. State becomes inaccessible at the boundary, but physical reclamation waits for a lookup if the process receives no traffic. |
| A-3 | Architecture assumption | The calculator is a local, single-process development app, following the existing loopback WSGI convention. No deployment, multi-worker, or high-availability target is specified; process-local sessions would not work across workers. |
| A-4 | Recommendation pending OQ-2/OQ-3 | Decimal-oriented arithmetic is preferred, but accepted syntax, sign/empty-input rules, bounds, precision, rounding, and formatting remain undecided. Do not claim exact behavior until confirmed. |
| R-1 | Risk | Missing, malformed, unknown, or expired session cookies must produce a replacement cookie on that same POST response; otherwise the next request cannot address newly created state. IF-1 to IF-7 and lifecycle tests define this behavior. |
| R-2 | Risk | OQ-1 leaves whether repeated memory-add replaces or accumulates unresolved. AC-7 proves a single add only; repeated additions cannot be accepted until the owner selects semantics. |
| R-3 | Risk | OQ-4 leaves browser support, accessibility, and performance targets open. The design makes no measurable quality claims; confirm targets before verification criteria are baselined. |
| R-4 | Risk | Lazy cleanup does not reclaim records while the process receives no session lookups. The 30-minute limit bounds logical validity, not exact physical reclamation time; revisit if deployment scale/resource targets are introduced. |

## Open questions

The following four requirement questions remain open and are not converted into design decisions:

| ID | Question | Design impact |
|---|---|---|
| OQ-1 | Does memory-add replace the stored value or accumulate the displayed value into it? | Determines `memory_add` state transition and repeated-add tests. |
| OQ-2 | Which numeric input formats are valid, including decimal separators and treatment of signs or empty input? | Determines request validation, input controls, and invalid-input classification. |
| OQ-3 | What numeric precision and rounding/display rules are required? | Determines numeric context, division behavior, result formatting, and equality tests. |
| OQ-4 | Which browser-support, accessibility, and performance targets are required? | Determines compatibility, accessibility validation, and measurable NFR tests. |

DD-8, AA-1, and AA-2 are approved architecture decisions requested to make session behavior implementable and address DR-3. They do not add to or resolve the four product OQs. A-1 remains proposed and unconfirmed.

## Traceability

| Requirement | Components / interfaces | Test |
|---|---|---|
| FR-1 | C-1, C-3, C-4; IF-2, IF-6 | AC-1 to AC-4 service and WSGI tests |
| FR-2 | C-1, C-2, C-3; IF-2 | AC-5 service and WSGI test |
| FR-3 | C-3 to C-5; IF-3 | AC-7; repeated-add semantics deferred by OQ-1 |
| FR-4 | C-1 to C-5; IF-4 | AC-7, AC-8 |
| FR-5 | C-1, C-3 to C-5; IF-5 | AC-8 |
| FR-6 (proposed) | C-1 to C-3; IF-2, IF-6 | AC-9 and AC-10 conditional on A-1 confirmation |
| NFR-1 | C-1, C-2, C-5 | No target to verify; OQ-4 required before baselining browser, accessibility, or performance checks |
| BR-1 | C-1, C-3, C-4; IF-2 | AC-6 |
| BR-2 | C-3; IF-2 | AC-5 |
| BR-3 | C-4, C-5; IF-1, IF-3 to IF-5, IF-7 | AC-7, AC-8 plus restart test proving fresh state after app restart |
| AC-1 | C-1 to C-4; IF-2 | Service unit + WSGI acceptance test for 12 + 8 = 20 |
| AC-2 | C-1 to C-4; IF-2 | Service unit + WSGI acceptance test for 12 - 8 = 4 |
| AC-3 | C-1 to C-4; IF-2 | Service unit + WSGI acceptance test for 12 * 8 = 96 |
| AC-4 | C-1 to C-4; IF-2 | Service unit + WSGI acceptance test for 12 / 4 = 3 |
| AC-5 | C-1 to C-4; IF-2 | Service unit + WSGI acceptance test for 20% -> 0.2 |
| AC-6 | C-1, C-3, C-4; IF-2 | WSGI test submitting `operand_a`, `operand_b`, and one operator; no precedence evaluation |
| AC-7 | C-1, C-3 to C-5; IF-1, IF-3, IF-4 | WSGI session flow storing 9, calculating again, and recalling 9 |
| AC-8 | C-1, C-3 to C-5; IF-1, IF-4, IF-5 | WSGI flow store, clear, recall; prior value is not returned |
| AC-9 | C-1 to C-3; IF-2, IF-6 | Conditional visible-feedback test only after A-1 confirmation and OQ-2 input definition |
| AC-10 | C-1 to C-3; IF-2, IF-6 | Conditional division-by-zero feedback test only after A-1 confirmation |
| Session identity and cookie issuance (DR-3) | C-1, C-4, C-5; IF-1 to IF-3, IF-7 | Two-session isolation; missing/malformed POST cookie issuance; GET cookie issuance |
| Server-side idle expiry and cleanup (DR-3) | C-1, C-4, C-5; IF-1 to IF-7 | Fake-clock expiry boundary and lazy-purge test |
| Volatile restart behavior (BR-3 / DR-3) | C-4, C-5; IF-7 | Fresh store/app test proves display and memory are not restored |