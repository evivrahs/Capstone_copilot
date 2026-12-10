---
story_id: CALC-101
title: "Basic Calculator with Percentage and Memory"
phase: design-review
status: Approved
version: "1.1"
inputs:
  - "01-requirements/requirements.md v1.1 (Approved)"
  - "02-architecture/architecture.md v1.2 (Approved)"
prepared_by: design-reviewer
revision_of: "03-design-review/design-review.md v1.0 (Draft; Not ready; stale inputs)"
verdict: "Ready with minor changes"
open_questions:
  - "OQ-1: Does memory-add replace the stored value or accumulate the displayed value?"
  - "OQ-2: Which numeric input formats are valid, including decimal separators and treatment of signs or empty input?"
  - "OQ-3: What numeric precision and rounding/display rules are required?"
  - "OQ-4: Which browser-support, accessibility, and performance targets are required?"
  - "A-1: Confirm the proposed visible UI feedback for invalid input and division by zero, including what is displayed."
approved_by: Vivek Sharma
approved_on: 2026-12-10
tools_used_source: "tool-usage log"
tools_used:
  - by: orchestrator
    tool: run_in_terminal
    calls: 10
    used_for: "python scripts/tool_usage.py, python scripts/trace_check.py, python scripts/sdlc_status.py"
  - by: orchestrator
    tool: read_file
    calls: 28
    used_for: ".github/skills/design-review/SKILL.md, .github/skills/design-review/template.md, .github/instructions/sdlc-artifacts.instructions.md, docs/sdlc/CALC-101/01-requirements/requirements.md, docs/sdlc/CALC-101/02-architecture/architecture.md (+12 more)"
  - by: orchestrator
    tool: apply_patch
    calls: 2
  - by: orchestrator
    tool: get_errors
    calls: 4
  - by: orchestrator
    tool: runSubagent
    calls: 2
  - by: orchestrator
    tool: list_dir
    calls: 1
    used_for: ".github/logs/active"
  - by: orchestrator
    tool: file_search
    calls: 1
---

# Design review: CALC-101

## Review scope and checks

This is a fresh review of the exact approved inputs recorded above. The prior Draft v1.0 review is treated as stale history, not as the current assessment. Reviewed the requirements approval narrative and CL-2 provenance, and the architecture's session contracts, cookie attributes, state model, lifecycle flows, risks, proposed lifecycle tests, traceability, and treatment of unresolved product choices. No input artifact was modified.

Ran `python scripts/trace_check.py CALC-101`. It passed: 6 FRs, 1 NFR, 3 business rules, 10 acceptance criteria, 5 components, 7 interfaces, 8 decisions, and 5 work items were counted; no untraced requirements, acceptance criteria, components, interfaces, or undefined cited IDs were reported. This validates identifier and planned-test coverage, not runtime behavior or completeness of route-specific test assertions.

## Findings

| ID | Severity | Evidence | Impact | Recommendation |
|---|---|---|---|---|
| DR-1 | Resolved (prior Major) | Requirements v1.1 front matter is `Approved`, version 1.1, with approver Vivek Sharma and approval date 2026-12-10. Its revision summary and story/scope narrative now say v1.0 and the v1.1 correction were approved, rather than describing the baseline as Draft. Architecture v1.2 repeats that corrected history. | The approval metadata and narrative now agree; this ambiguity no longer blocks use of the baseline. | Closed for this review. Preserve the current approval narrative in downstream artifacts. |
| DR-2 | Resolved (prior Minor) | Requirements v1.1 says CL-2 had no separate chat answer. It attributes direct percentage-to-decimal conversion to the complete requirements v1.0 document explicitly approved on 2026-12-10, and repeats that distinction in CL-2, FR-2, BR-2, and traceability. Architecture v1.2 likewise describes the rule as retained from the approved baseline, not a standalone user clarification. | The rule remains specified and traceable without overstating its provenance. | Closed for this review. Treat percentage conversion as an approved-baseline decision unless that baseline is formally changed. |
| DR-3 | Resolved (prior Major) | Architecture v1.2 defines a browser-session cookie with no `Expires`/`Max-Age`, shared across same-origin tabs in one browser cookie jar; distinct cookie jars have distinct opaque tokens and state. IF-1 creates/resolves a session on `GET /calculator` and returns `Set-Cookie` on every GET. IF-2 through IF-5 resolve/create before their POST actions and require the replacement cookie on the same response whenever the POST creates or replaces a session. C-1 and IF-7 cover missing, malformed, unknown, and expired tokens. C-5 uses server-side `last_activity`, expires at 30 idle minutes, removes all expired records lazily on each lookup, and treats the requested expired token as absent. The process-local map is empty after restart. The test approach specifies two-session display/memory isolation, GET and POST cookie issuance, fake-clock boundary and expired-record cleanup, and a fresh-store restart test. | The prior ambiguity about session identity, POST addressability, logical expiry, isolation, and restart behavior is addressed by explicit contracts and planned tests. The 30-minute threshold and shared-tab scope are approved architecture decisions, not newly inferred product requirements. Lazy cleanup means physical removal waits for a later lookup; this is explicitly documented as a limitation, not a guarantee of reclamation at the 30-minute instant. | Closed as an architecture defect. Add the route-coverage assertion in DR-5 to make the specified POST contract fully testable. Keep DD-8/AA-1/AA-2 classified as architecture decisions, not product requirements. |
| DR-4 | Note | Requirements v1.1 NFR-1 states that no measurable targets were supplied and leaves browser, accessibility, and performance targets in OQ-4. Architecture v1.2 makes no measurable compliance claim and explicitly defers verification targets. | Verification cannot establish conformance to targets that have not been defined. This remains a product/requirements gap, not an architecture defect; inventing thresholds would change the approved requirements. | Keep OQ-4 open. The product owner should define targets or explicitly retain no measurable NFR commitments before verification criteria are baselined. |
| DR-5 | Minor | The lifecycle test plan's “Missing/malformed cookie issuance” case explicitly exercises a cookie-less GET and missing/malformed cookies on a POST operation. IF-3, IF-4, and IF-5 separately promise same-response cookie issuance when memory-add, memory-recall, or memory-clear creates/replaces a session, but the listed test does not explicitly exercise those three POST endpoints. The expiry test expects a fresh token for an expired cookie, but the plan does not explicitly say to assert that the replacement `Set-Cookie` is present on that same response for each endpoint. | A route-specific omission in response-header handling could pass the planned representative operation test while violating the contract on a memory route. This is a narrow test-plan completeness gap; the interface behavior itself is specified. | Add a parameterized WSGI test for `/calculator/operate`, `/calculator/memory/add`, `/calculator/memory/recall`, and `/calculator/memory/clear` with a missing cookie, asserting that each response contains its replacement `Set-Cookie`. Assert same-response replacement for malformed, unknown, and expired identities through the shared resolver or route matrix, without asserting unresolved memory semantics. |

## Session lifecycle assessment

- **Cookie issuance:** `GET /calculator` is the only defined GET route and emits the resolved cookie on every GET. All four defined POST routes resolve a session before action handling; the architecture says a created/replaced identity is returned on that same response. The remaining gap is test-plan coverage of each POST endpoint, recorded as DR-5.
- **Scope and isolation:** the cookie is browser-session scoped (no expiry attributes), shared across same-origin tabs in one cookie jar, and separated across distinct jars. Opaque random tokens map to independent server-side state; calculator values are not encoded in cookies. A two-jar isolation test is specified.
- **Idle expiry and cleanup:** the server uses a 30-minute idle threshold, refreshed on each calculator session lookup. At or beyond the boundary the token is treated as absent; each lookup lazily removes all expired entries. Thus logical validity ends at the threshold, while physical reclamation waits for traffic. Architecture v1.2 explicitly accepts and records that distinction; no cleanup deadline was present in the product requirements.
- **Restart:** state is process-local and no calculator values are persisted. A new process/store starts empty, so an old cookie cannot restore state. A fresh-store WSGI test is specified.
- **Test evidence status:** these lifecycle cases are architecture test plans, not executed implementation tests; CALC-101 has no implementation code in the reviewed inputs. The trace checker passed planned trace links only.

## Decisions / questions for the human

- DR-1 and DR-2 are closed by the approved requirements v1.1 corrections.
- DR-3 is closed as a design defect: session creation, cookie scope, expiry, cleanup, isolation, and restart behavior are now specified. DR-5 captures the remaining test-plan omission for cookie issuance on each memory POST route.
- OQ-1 to OQ-4 remain open product questions. In particular, memory-add semantics and numeric syntax/precision are not resolved by the architecture's recommendations.
- A-1 remains a proposed, unconfirmed assumption. Do not present visible invalid-input or division-by-zero feedback as approved product behavior until confirmed.
- The 30-minute idle expiry, browser-session cookie scope, and lazy cleanup are explicit approved architecture decisions. They do not answer product OQs or add requirements. The limitation that cleanup waits for traffic is documented and accepted as a consequence of the chosen mechanism; no reclamation deadline is inferred.
- NFR-1 remains without measurable targets. OQ-4 should be resolved, or its absence explicitly retained, before verification baselines are set.

## Verdict: Ready with minor changes

The approval and provenance findings are corrected, and the session lifecycle now has implementable contracts and planned coverage for isolation, expiry, cleanup, and restart. The approved architecture is suitable to proceed with the documented minor addition to lifecycle test coverage in DR-5. This verdict does not close OQ-1 to OQ-4 or A-1, establish measurable NFRs, or claim that implementation tests have run. This review was Approved by Vivek Sharma on 2026-12-10.