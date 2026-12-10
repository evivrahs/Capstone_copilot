---
story_id: CALC-101
title: "Basic Calculator with Percentage and Memory"
phase: requirements
status: Approved
version: "1.1"
source: "01-requirements/source/CALC-101-basic-calculator-percent-memory.docx"
inputs:
  - "story/CALC-101-basic-calculator-percent-memory.docx"
prepared_by: requirements-analyst
open_questions: 4
revision_of: "01-requirements/requirements.md v1.0 (Approved)"
review_findings_addressed: "DR-1 and DR-2 from Draft design-review v1.0, reopened by user"
approved_by: Vivek Sharma
approved_on: 2026-12-10
tools_used_source: "tool-usage log"
tools_used:
  - by: orchestrator
    tool: run_in_terminal
    calls: 8
    used_for: "Remove-Item, python scripts/read_story.py, python scripts/sdlc_status.py"
  - by: orchestrator
    tool: list_dir
    calls: 2
    used_for: "docs/sdlc/CALC-101/01-requirements/source, docs/sdlc/CALC-101/reports"
  - by: orchestrator
    tool: read_file
    calls: 10
    used_for: ".github/instructions/sdlc-artifacts.instructions.md, .github/skills/requirements/SKILL.md, docs/sdlc/CALC-101/01-requirements/requirements.md, .github/skills/requirements/template.md, docs/sdlc/CALC-101/02-architecture/architecture.md (+3 more)"
  - by: orchestrator
    tool: file_search
    calls: 1
  - by: orchestrator
    tool: apply_patch
    calls: 3
  - by: orchestrator
    tool: get_errors
    calls: 2
  - by: orchestrator
    tool: runSubagent
    calls: 1
---

# Requirements: CALC-101 — Basic Calculator with Percentage and Memory

## Revision summary

- Requirements v1.0 was Approved by Vivek Sharma on 2026-12-10. This v1.1 correction was Approved by Vivek Sharma on 2026-12-10.
- In response to DR-1, the stale Draft narrative is corrected. In response to DR-2, percentage semantics are attributed to the explicitly approved v1.0 baseline, not a standalone chat clarification.
- No calculator behavior is changed. A-1 and all four open questions remain unresolved.

## Story and scope

As someone who needs to make quick everyday calculations, the user wants a web-based calculator for common arithmetic, percentage conversion, and temporary memory functions, so values can be calculated and reused.

Scope is limited to addition, subtraction, multiplication, division, direct percentage-to-decimal conversion, and temporary memory actions to add the displayed value, recall it, and clear it. Calculations are performed one operation at a time; expression evaluation with operator precedence is not included.

The supplied story is a discovery story. The complete requirements v1.0 document was explicitly approved on 2026-12-10. This v1.1 correction was approved by Vivek Sharma on 2026-12-10; it does not change calculator behavior from v1.0. The proposed assumption and unresolved questions remain unconfirmed and open.

Source provenance: The original story is `story/CALC-101-basic-calculator-percent-memory.docx`; its text was extracted with `scripts/read_story.py` and the DOCX was copied unchanged to `01-requirements/source/CALC-101-basic-calculator-percent-memory.docx`. CL-1, CL-3, and CL-5 are answers supplied by the user for this Requirements phase. The user did not separately answer percentage semantics in chat (CL-2); direct percentage-to-decimal behavior appears in the complete requirements v1.0 document, which Vivek Sharma explicitly approved on 2026-12-10. It is therefore retained as an approved-baseline decision, not represented as a standalone user clarification. CL-4 is not recorded as a user answer; A-1 is a proposed assumption for confirmation.

## Clarifications and assumptions

### Clarification log

| ID | Discovery question | User answer | Status |
|---|---|---|---|
| CL-1 | What type of application is required? | A web app. | Answered |
| CL-2 | What does percentage mean? | No separate answer was supplied in chat. Direct percentage-to-decimal conversion is specified in the complete v1.0 requirements document, explicitly approved by Vivek Sharma on 2026-12-10. | Approved-baseline decision; not a standalone clarification |
| CL-3 | Are chained operations and precedence supported? | One operation at a time; not expressions with precedence. | Answered |
| CL-4 | How should invalid input and division by zero be shown? | No specific feedback behavior was supplied as a user answer. | Proposed assumption A-1; confirmation required |
| CL-5 | How long should memory persist? | Only for the current application session; it is not persisted after restart. | Answered |

### Proposed assumptions

| ID | Assumption | Confirmation needed |
|---|---|---|
| A-1 | For invalid input and division by zero, the web app should provide visible UI error feedback. This is a proposed assumption, not a user answer. | Product owner to confirm the feedback behavior and whether an invalid calculation result is displayed. |

### Unresolved questions

| ID | Question |
|---|---|
| OQ-1 | Does the memory-add action replace the stored value or accumulate the displayed value into it? |
| OQ-2 | Which numeric input formats are valid, including decimal separators and treatment of signs or empty input? |
| OQ-3 | What numeric precision and rounding/display rules are required? |
| OQ-4 | Which browser-support, accessibility, and performance targets are required? |

## Functional requirements

| ID | Requirement | Priority | Rationale |
|---|---|---|---|
| FR-1 | The web app shall calculate addition, subtraction, multiplication, and division for numeric values, one operation at a time. | Must | Core arithmetic requested by the story and clarified operation model. |
| FR-2 | The web app shall convert a percentage value directly to its decimal equivalent (for example, 20% to 0.2), not calculate a percentage of another value. | Must | This behavior is retained from the complete v1.0 requirements baseline, explicitly approved on 2026-12-10; it was not separately answered in chat. |
| FR-3 | The web app shall provide a memory action to add the currently displayed value to temporary memory. Whether this action replaces or accumulates memory remains unresolved. | Must | Memory-add action requested; detailed semantics need confirmation. |
| FR-4 | The web app shall provide an action to recall the value held in temporary memory. | Must | Memory recall requested by the story. |
| FR-5 | The web app shall provide an action to clear temporary memory. | Must | Memory clear requested by the story. |
| FR-6 | Proposed assumption A-1: the web app shall provide visible UI error feedback for invalid input and division by zero. | Proposed | Candidate behavior for the discovery question; not confirmed by the user. |

## Non-functional requirements

| ID | Requirement | Measure / threshold | Rationale |
|---|---|---|---|
| NFR-1 | No measurable non-functional targets are specified in the supplied story or user clarifications. | Not specified; confirm the targets listed in OQ-4 before baselining. | Avoids inventing browser, accessibility, or performance commitments. |

## Business rules

| ID | Rule | Evidence |
|---|---|---|
| BR-1 | A calculation consists of one operation at a time; the calculator does not evaluate expressions using operator precedence. | User clarification CL-3. |
| BR-2 | A percentage operation converts the percentage value directly to its decimal equivalent (percentage divided by 100); it does not calculate a percentage of another value. | Approved requirements baseline v1.0, explicitly approved by Vivek Sharma on 2026-12-10; not a standalone user clarification. |
| BR-3 | Temporary memory is available during the current application session and is not persisted after the application restarts. | User clarification CL-5. |

## Acceptance criteria

| ID | Given | When | Then |
|---|---|---|---|
| AC-1 | The values 12 and 8 are entered as operands. | The user performs addition. | The web app displays 20. |
| AC-2 | The values 12 and 8 are entered as operands. | The user performs subtraction. | The web app displays 4. |
| AC-3 | The values 12 and 8 are entered as operands. | The user performs multiplication. | The web app displays 96. |
| AC-4 | The values 12 and 4 are entered as operands. | The user performs division. | The web app displays 3. |
| AC-5 | The percentage value is 20%, using the direct-conversion behavior in the approved v1.0 baseline. | The user performs percentage conversion. | The web app displays its decimal equivalent, 0.2. |
| AC-6 | Two operands and one arithmetic operator are selected. | The user performs the calculation. | The web app evaluates that single operation; it does not evaluate a multi-operator expression using precedence. |
| AC-7 | The displayed value is 9 in the current application session. | The user adds it to memory, performs another calculation, and recalls memory. | The recalled value is 9. |
| AC-8 | A value has been added to memory in the current session. | The user clears memory and then recalls it. | The previously stored value is no longer returned from memory. |
| AC-9 | The app receives input it treats as invalid. | The user attempts a calculation. | Proposed assumption A-1: visible UI error feedback is provided. |
| AC-10 | The operands are a nonzero numeric value and zero. | The user performs division. | Proposed assumption A-1: visible UI error feedback is provided. |

## Out of scope

- Evaluating chained arithmetic expressions or applying operator precedence.
- Calculating a percentage of another value.
- Persisting temporary memory after the application restarts.

No additional calculator capabilities are specified by the source story.

## Traceability

| Requirement | Story evidence | Clarification / assumption |
|---|---|---|
| FR-1 | Requested Scope: four basic arithmetic operations. | CL-1 and CL-3; BR-1. |
| FR-2 | Requested Scope: percentage function for everyday use. | Direct-conversion semantics retained from approved requirements v1.0; BR-2. CL-2 was not a standalone chat clarification. |
| FR-3 | Requested Scope: add the displayed value to memory; illustrative example describes storing a displayed value. | OQ-1; exact add semantics are unresolved. |
| FR-4 | Requested Scope: recall memory; illustrative example describes recalling the stored value. | CL-5; BR-3. |
| FR-5 | Requested Scope: clear memory. | CL-5; BR-3. |
| FR-6 | Discovery question asks how invalid input and division by zero are shown. | A-1; proposed only and awaiting confirmation. |
| NFR-1 | The source story and clarifications provide no measurable quality target. | OQ-4. |
| BR-1 | Discovery question asks about chained operations and operator precedence. | CL-3. |
| BR-2 | Discovery question asks what percentage means. | Direct-conversion semantics are an approved-baseline decision from requirements v1.0, not a standalone chat answer (CL-2). |
| BR-3 | Discovery question asks how long memory should persist. | CL-5. |
| AC-1 | Illustrative example: adding 12 and 8 displays 20. | FR-1. |
| AC-2 | Requested Scope: subtraction. | FR-1; sample operands define this acceptance example only. |
| AC-3 | Requested Scope: multiplication. | FR-1; sample operands define this acceptance example only. |
| AC-4 | Requested Scope: division. | FR-1; sample operands define this acceptance example only. |
| AC-5 | Requested Scope: percentage function. | Direct conversion is retained from the explicitly approved requirements v1.0 baseline; FR-2 and BR-2. |
| AC-6 | Discovery question asks about chained operations and precedence. | CL-3; BR-1. |
| AC-7 | Illustrative example: store a displayed value, perform another calculation, then recall it. | CL-5; FR-3, FR-4, BR-3; OQ-1 affects repeated additions. |
| AC-8 | Requested Scope: clear memory. | FR-5; BR-3. |
| AC-9 | Discovery question asks how invalid input is shown. | A-1; proposed assumption requiring confirmation. |
| AC-10 | Discovery question asks how division by zero is shown. | A-1; proposed assumption requiring confirmation. |