---
story_id: CALC-101
title: "Basic Calculator with Percentage and Memory"
phase: implementation-plan
status: Approved
version: "1.0"
inputs:
  - "01-requirements/requirements.md v1.1 (Approved)"
  - "02-architecture/architecture.md v1.2 (Approved)"
  - "03-design-review/design-review.md v1.1 (Approved)"
prepared_by: planner
approved_by: Vivek Sharma
approved_on: 2026-12-10
tools_used_source: "tool-usage log"
tools_used:
  - by: orchestrator
    tool: run_in_terminal
    calls: 5
    used_for: "python scripts/tool_usage.py, python scripts/trace_check.py, python scripts/sdlc_status.py"
  - by: orchestrator
    tool: read_file
    calls: 12
    used_for: ".github/skills/implementation-planning/SKILL.md, .github/sdlc-pipeline.json, .github/instructions/sdlc-artifacts.instructions.md, docs/sdlc/CALC-101/03-design-review/design-review.md, docs/sdlc/CALC-101/01-requirements/requirements.md (+6 more)"
  - by: orchestrator
    tool: apply_patch
    calls: 2
  - by: orchestrator
    tool: get_errors
    calls: 2
  - by: orchestrator
    tool: runSubagent
    calls: 1
open_questions:
  - "OQ-1: memory-add replace or accumulate"
  - "OQ-2: accepted numeric input formats"
  - "OQ-3: precision, rounding, and display rules"
  - "OQ-4: browser, accessibility, and performance targets"
  - "A-1: visible feedback behavior for invalid input and division by zero"
---

# Implementation plan: CALC-101 — Basic Calculator with Percentage and Memory

## Constraints and commands

- The exact inputs are Requirements v1.1 (Approved), Architecture v1.2 (Approved), and Design Review v1.1 (Approved), listed in the front matter. The approved requirements narrative and percentage provenance from v1.0 must remain intact; do not restate percentage as a separate chat clarification.
- **Implementation gate:** IT-1 must record an explicit product-owner disposition for each of OQ-1 through OQ-4 and A-1 before any code task starts. A disposition may resolve the choice or explicitly authorize deferral with its scope and acceptance-test consequences. Until then, IT-2 through IT-7 are blocked. A recommendation in the architecture is not a disposition. Do not silently choose memory semantics, number syntax/precision/formatting, error presentation, or measurable NFR targets.
- AC-9 and AC-10 are conditional on A-1 being confirmed. If A-1 is explicitly rejected, record the product-owner disposition and do not claim those proposed outcomes as requirements or passing behavior. If deferred, their tests remain pending and implementation completion cannot claim them verified.
- Follow the architecture's approved design: isolate the calculator in `shop/calculator/`, use standard-library WSGI and server-rendered HTML, keep state in process memory, and expose `python -m shop.calculator`. Do not modify the existing order application behavior or introduce a database/dependency.
- Implementation write scope is `shop/` plus `docs/sdlc/CALC-101/05-implementation/`. This plan is the only Phase 4 file to write; no other phase artifacts are in scope.
- Repository root is the working directory. `shop/README.md` specifies Python 3.10+ and standard-library-only: install command is **none**; no `requirements.txt` or third-party package is needed.
- Focused shop tests: `python -m unittest discover -s shop/tests -t .`. Pipeline tests: `python -m unittest discover tests`. Run both after implementation; neither command starts a server or uses the network.
- Local smoke run after implementation: `python -m shop.calculator` (default loopback bind; use the documented address printed by the app). Stop with Ctrl+C.

## Milestones

| Milestone | Tasks | Runnable result |
|---|---|---|
| M1: Calculator core | IT-1 to IT-3, after the decision gate | `python -m unittest discover -s shop/tests -t .` passes for the service and deterministic session-store tests. No HTTP behavior is claimed yet. |
| M2: Local web calculator | IT-4 to IT-6 | The in-process WSGI route/session suite passes, and `python -m shop.calculator` starts the independent local app. Includes cookie replacement behavior and DR-5 route coverage. |
| M3: Acceptance and handoff | IT-7 | Acceptance tests for confirmed criteria and all unconditionally applicable tests pass; both shop and pipeline test commands pass. Conditional AC-9/10 are reported according to the recorded A-1 disposition, not represented as passed when pending. `shop/README.md` documents the calculator run/test commands. |

## Tasks

| ID | Task | Dependencies / blocked by | Files | Tests | Definition of done |
|---|---|---|---|---|---|
| IT-1 | Product decision gate and implementation baseline | Implements architecture work item T-1. Prerequisite to IT-2 through IT-7. Blocked until the product owner resolves or explicitly dispositions OQ-1, OQ-2, OQ-3, OQ-4, and A-1. | No product files. The implementer records the supplied dispositions and their consequences in `docs/sdlc/CALC-101/05-implementation/implementation.md` when Phase 5 begins. | Review each decision against the requirements/architecture baseline; no behavior test substitutes for owner disposition. | Every item has a traceable owner disposition; any deferred item has explicit limits and test consequences. No unresolved choice is treated as confirmed. Otherwise all code tasks remain blocked. |
| IT-2 | Calculator package, state model, errors, and service | Implements architecture work item T-2. Depends on IT-1. OQ-1 through OQ-3 dispositions must define the memory transition and numeric behavior to implement; defer only if the owner explicitly limits what is built. | `shop/calculator/__init__.py`, `models.py`, `errors.py`, `service.py`; `shop/tests/test_calculator_service.py` | Unit tests for AC-1 through AC-5 and service-level memory behavior supporting AC-7/AC-8; test exact approved examples without asserting unapproved general formatting or precision. | C-3/C-4 and IF-6 implement the approved one-operation arithmetic, direct percentage conversion, and disposition-approved memory behavior. Pure service tests pass; no HTTP/view imports in the service. No unresolved semantics are inferred. |
| IT-3 | Volatile session store and lifecycle | Implements architecture work item T-3. Depends on IT-2; implement DD-8/AA-1/AA-2 as approved architecture decisions, without treating them as product answers. | `shop/calculator/sessions.py`; `shop/tests/test_calculator_sessions.py`; shared test helpers only if needed under `shop/tests/` | Fake-clock tests for idle refresh, expiration at the architecture boundary, lazy removal, per-token isolation, and fresh-store/restart behavior. | C-5/IF-7 use opaque random identifiers and process-local state; state is not persisted. Expired records are removed on lookup; restarted stores do not restore old display or memory. Tests are deterministic and pass. |
| IT-4 | Server-rendered calculator views | Implements the view portion of architecture work item T-4. Depends on IT-2. A-1 is not needed to render confirmed functionality; do not present proposed error feedback as settled. | `shop/calculator/views.py`; `shop/tests/test_calculator_views.py` | Rendering tests for labeled controls, one-operation form, direct-percent action, escaping of dynamic values, and confirmed error states only. | C-2 renders confirmed calculator state with escaped dynamic values and semantic forms. No JavaScript or dynamic values in scripts/styles/URLs. Unconfirmed feedback and empty-memory wording are not hard-coded as product behavior. |
| IT-5 | WSGI app, routes, parsing boundary, and session-cookie handling | Implements the web portion of architecture work item T-4. Depends on IT-2, IT-3, and IT-4. IT-1 gate remains mandatory. | `shop/calculator/web.py`; `shop/tests/test_calculator_web.py`; `shop/tests/helpers.py` if a reusable in-process WSGI helper is needed | Route tests for GET and all four POST routes; valid cookie behavior; malformed form handling; DR-5 parameterized identity/route matrix; safe headers and metadata-only logging. | C-1 and IF-1 through IF-5 connect to C-2/C-3/C-5. Resolve session before action handling. Every GET emits the resolved cookie; any POST that creates/replaces an identity returns its replacement cookie in that same response. Never log tokens or calculator values. |
| IT-6 | Independent calculator entry point | IT-5 | `shop/calculator/__main__.py` | Entry-point smoke check by starting `python -m shop.calculator`; retain in-process tests for behavior. | The calculator starts independently on loopback with the documented default, without changing `python -m shop` or requiring an order database. |
| IT-7 | Acceptance coverage, README, and complete verification | Implements architecture work item T-5. Depends on IT-2 through IT-6. AC-9/AC-10 assertions remain conditional on A-1 and the OQ-2 invalid-input definition. | `shop/tests/test_calculator_acceptance.py`; `shop/README.md` | Run `python -m unittest discover -s shop/tests -t .` and `python -m unittest discover tests`; run `python -m shop.calculator` for the local smoke check. | AC-1 through AC-8 have executable acceptance coverage. AC-9/AC-10 have explicitly conditional tests or a recorded not-applicable/deferred disposition. README documents no install step, run command, test commands, and local-only status. Both suites pass, and outcomes/limitations are accurately recorded. |

### DR-5 required route matrix (IT-5)

Use a parameterized in-process WSGI test over each POST path: `/calculator/operate`, `/calculator/memory/add`, `/calculator/memory/recall`, and `/calculator/memory/clear`. For each path, exercise missing, malformed, unknown, and expired identities. Assert that the response to that same POST contains a newly issued `Set-Cookie` identity, and that the replacement identity resolves to fresh isolated state. For expiry, use an injected fake clock and an identity known to have expired. Assertions concern cookie issuance/replacement and session isolation only; do not assert memory-add semantics, empty-memory wording, invalid-input feedback, status/message details, or numeric formatting in these cases. The route/action can return its contract-appropriate outcome while the test checks the response header.

## Acceptance-criterion test matrix

AC-9 and AC-10 are conditional tests, not confirmed error-handling commitments. Use the invalid-input example and visible feedback assertion only after the product owner confirms A-1 and OQ-2 defines the input as invalid. Do not add a stronger state-preservation or formatting assertion unless approved.

| AC | Task | Test |
|---|---|---|
| AC-1 | IT-2, IT-7 | `test_ac1_addition_12_and_8_displays_20` in `shop/tests/test_calculator_acceptance.py`; verify the approved example through the service and WSGI flow. |
| AC-2 | IT-2, IT-7 | `test_ac2_subtraction_12_and_8_displays_4` in `shop/tests/test_calculator_acceptance.py`. |
| AC-3 | IT-2, IT-7 | `test_ac3_multiplication_12_and_8_displays_96` in `shop/tests/test_calculator_acceptance.py`. |
| AC-4 | IT-2, IT-7 | `test_ac4_division_12_and_4_displays_3` in `shop/tests/test_calculator_acceptance.py`. |
| AC-5 | IT-2, IT-7 | `test_ac5_percent_20_converts_directly_to_0_2` in `shop/tests/test_calculator_acceptance.py`; no base operand is involved. Keep broader precision/format assertions to the OQ-3 disposition. |
| AC-6 | IT-5, IT-7 | `test_ac6_submits_and_evaluates_one_operation` in `shop/tests/test_calculator_acceptance.py`; submit one pair of operands and one selected operator and verify that result. Do not prescribe rejection text for extra or malformed fields beyond the approved interface. |
| AC-7 | IT-2, IT-5, IT-7 | `test_ac7_recall_returns_value_after_intervening_calculation` in `shop/tests/test_calculator_acceptance.py`; set display to 9, add once to initially empty memory, calculate a different result, then recall 9. This avoids deciding repeated-add semantics in OQ-1. |
| AC-8 | IT-2, IT-5, IT-7 | `test_ac8_clear_removes_previously_stored_memory` in `shop/tests/test_calculator_acceptance.py`; store, clear, and assert the former value is not returned from memory. Do not assert empty-memory wording or another unspecified presentation. |
| AC-9 (conditional) | IT-1, IT-5, IT-7 | `test_ac9_invalid_input_feedback` in `shop/tests/test_calculator_acceptance.py`, enabled only if A-1 is confirmed and OQ-2 supplies the invalid example. Until then mark pending; do not claim pass. |
| AC-10 (conditional) | IT-1, IT-5, IT-7 | `test_ac10_division_by_zero_feedback` in `shop/tests/test_calculator_acceptance.py`, enabled only if A-1 is confirmed. Until then mark pending; do not claim pass. |

## Design-review findings disposition

| DR | Planned action | Task |
|---|---|---|
| DR-1 (resolved) | Preserve the corrected approval narrative and exact approved requirements provenance; do not reintroduce the stale Draft wording. | IT-1, IT-7 |
| DR-2 (resolved) | Treat direct percentage-to-decimal conversion as an approved-baseline decision from Requirements v1.0, retained in approved v1.1, not as a separate chat clarification. Test AC-5 against that behavior. | IT-1, IT-2, IT-7 |
| DR-3 (resolved) | Implement the approved browser-session cookie scope, same-origin tab sharing, distinct-cookie isolation, 30-minute idle expiry, lazy cleanup, and restart-clears-state behavior. Verify GET/POST issuance, isolation, expiry, and restart. These are architecture decisions, not resolutions of product OQs. | IT-3, IT-5 |
| DR-4 (Note) | Keep OQ-4 open until explicit product-owner disposition. Do not invent browser-support, accessibility-conformance, or performance targets or report NFR-1 as measured/compliant without targets. | IT-1, IT-7 |
| DR-5 (Minor) | Add the required parameterized missing-cookie POST test for operate, memory/add, memory/recall, and memory/clear; also assert same-response replacement for malformed, unknown, and expired identities. Avoid memory/error/number-format assumptions in this header-focused test. | IT-5 |

## Risks and sequencing notes

- A-1 is proposed, not confirmed. Preserve conditional status for AC-9 and AC-10 through implementation and verification unless explicitly confirmed by the product owner.
- OQ-1 affects repeated memory-add only; AC-7's single add into empty memory is testable without choosing replace-versus-accumulate. Do not test repeated adds until disposition.
- OQ-2/OQ-3 control accepted syntax, numeric bounds, precision, rounding, and display. The specified numeric examples can be tested, but they do not establish a general number-format contract.
- OQ-4/NFR-1 has no measurable threshold. An explicit disposition may retain no measurable NFR commitment; it must not be converted into invented targets or a false pass.
- DR-5 tests all four POST endpoints across all four invalid/missing identity classes so route-specific response handling cannot be hidden by a shared-resolver-only test.
- This plan v1.0 is Approved by Vivek Sharma on 2026-12-10. Approval of the plan does not resolve OQ-1 to OQ-4 or A-1; no implementation task may start until IT-1 records explicit product-owner dispositions. Phase 4 does not write implementation code or authorize commits.