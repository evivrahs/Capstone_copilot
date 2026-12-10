---
story_id: CALC-101
title: "Basic Calculator with Percentage and Memory"
phase: implementation
status: Draft
version: "1.0"
inputs:
  - "01-requirements/requirements.md v1.1 (Approved)"
  - "02-architecture/architecture.md v1.2 (Approved)"
  - "03-design-review/design-review.md v1.1 (Approved)"
  - "04-implementation-plan/implementation-plan.md v1.0 (Approved)"
prepared_by: implementer
tasks_done: "0/7"
tests_passed: 0
tests_failed: 0
approved_by: null
approved_on: null
open_questions:
  - "OQ-1: memory-add replace or accumulate"
  - "OQ-2: accepted numeric input formats and bounds"
  - "OQ-3: precision, rounding, and display rules"
  - "OQ-4: measurable browser, accessibility, and performance targets or none"
  - "A-1: visible inline feedback and prior-display behavior"
---

# Implementation: CALC-101

## Summary
IT-1 is **Awaiting owner dispositions**. The approved requirements, architecture, design review, and implementation plan leave OQ-1 through OQ-4 and proposed assumption A-1 unresolved. No choice or answer is inferred here. IT-2 through IT-7 remain blocked until IT-1 records an explicit, traceable product-owner disposition for every item, including scope and test consequences for any deferral.

Recommendations below are suggestions only, not decisions or approved behavior. Please reply with the selected option or a custom disposition for each item.

## Owner decisions requested

1. **OQ-1: Memory-add semantics**
   - **A. Replace:** memory becomes the currently displayed value each time memory-add is used.
   - **B. Accumulate:** add the displayed value to existing memory; when memory is empty, the first add initializes it to the displayed value.
   - **C. Defer this item:** specify the interim scope and test consequences.
   - **Recommendation only: B**, accumulate, with the first add initializing empty memory.

2. **OQ-2: Accepted numeric formats and bounds**
   - **A. Use this candidate:** optional leading `+` or `-`; ASCII digits with an optional decimal point and 1-8 fractional digits; no grouping separators or scientific notation; trim surrounding whitespace; reject empty/sign-only values. Limit inputs and results to at most 12 integer digits and absolute value no greater than `999999999999.99999999`; reject out-of-range results.
   - **B. Specify another grammar and explicit input/result limits** (including sign, decimal separator, whitespace, grouping, scientific notation, and empty input).
   - **C. Defer this item:** specify which numeric cases are excluded from implementation and testing; affected numeric tasks may remain blocked.
   - **Recommendation only: A.**

3. **OQ-3: Precision, rounding, and display**
   - **A. Use this candidate:** decimal arithmetic; round calculated results to at most 8 fractional digits using half-even; omit insignificant trailing zeros and the decimal point when the result is an integer.
   - **B. Specify another arithmetic/precision policy, maximum result scale, tie-breaking rule (such as half-even or half-up), and trailing-zero/display policy.**
   - **C. Defer this item:** specify which calculations/display cases are out of scope and which tests remain pending; affected numeric tasks may remain blocked.
   - **Recommendation only: A.**

4. **OQ-4: Browser, accessibility, and performance targets**
   - **A. Define measurable targets** for supported browsers, accessibility/conformance, and performance; identify the versions, criteria, and thresholds to verify.
   - **B. Explicitly retain no measurable targets for this release.** This does not claim measured browser, accessibility, or performance compliance.
   - **C. Defer this item:** state that no compliance claim or target-based verification will be made until resolved; IT-7 may remain blocked for affected verification.
   - **Recommendation only: B**, retain no measurable targets, consistent with the approved requirements' NFR-1.

5. **A-1: Invalid input and division-by-zero feedback**
   - **A. Confirm visible inline feedback for both cases and keep the prior display unchanged.**
   - **B. Confirm visible inline feedback but specify whether and how the prior display changes.**
   - **C. Reject the proposed visible-feedback behavior and specify the intended alternative behavior, including prior-display handling.**
   - **D. Defer this item:** AC-9/AC-10 remain conditional and unverified; affected error-feedback work may remain blocked.
   - **Recommendation only: A**, show inline feedback and preserve the prior display.

For **every deferred item**, explicitly record the allowed interim behavior, excluded scope, affected acceptance/test criteria, and whether the related implementation task may proceed in that limited scope. The implementation plan requires these consequences to be recorded; a deferral can leave affected tasks blocked. No recommendation above counts as an owner disposition.

## Run and test commands
None. No product code or tests were run, as IT-1 is a decision gate and the request excludes implementation work.

## Task log
| Task | Status | Files | Tests | Evidence / deviations |
|---|---|---|---|---|
| IT-1 | Awaiting owner dispositions | This implementation record only | None | OQ-1 through OQ-4 and A-1 are unresolved in the approved inputs. Questions and non-binding recommendations recorded; no choices inferred. |
| IT-2 | Blocked | None | Not run | Depends on IT-1; memory and numeric behavior need owner dispositions. |
| IT-3 | Blocked | None | Not run | Depends on IT-1 and IT-2; approved architecture decisions remain distinct from product dispositions. |
| IT-4 | Blocked | None | Not run | Depends on IT-1 and IT-2; do not implement unconfirmed error behavior. |
| IT-5 | Blocked | None | Not run | Depends on IT-1 through IT-4; numeric parsing and error behavior remain unresolved. |
| IT-6 | Blocked | None | Not run | Depends on IT-5. |
| IT-7 | Blocked | None | Not run | Depends on IT-2 through IT-6; conditional AC-9/AC-10 and OQ-4 verification remain unresolved. |

## Files changed
- `docs/sdlc/CALC-101/05-implementation/implementation.md` (Draft v1.0)

## Test results
No code or tests were run. `tests_passed: 0` and `tests_failed: 0` are counts, not a test pass claim.

## Design and plan deviations
None. Work is limited to IT-1 as requested; implementation tasks have not started.

## Known issues and open questions
Owner dispositions are required for OQ-1, OQ-2, OQ-3, OQ-4, and A-1. IT-2 through IT-7 remain blocked pending those dispositions. This document remains Draft; no approval is recorded.