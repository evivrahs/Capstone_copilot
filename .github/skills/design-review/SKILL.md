---
name: design-review
description: "Independently assess an approved architecture for completeness, traceability, security, privacy, NFRs, errors, testability, operability, simplicity, and risks."
user-invocable: true
---

Read `template.md`, approved requirements, and architecture. Run `python scripts/trace_check.py <STORY-ID>`. Review evidence, not just headings. Classify each actionable issue as Blocker, Major, Minor, or Note and give a concrete recommendation. Distinguish an architecture defect from an unresolved requirement. Do not edit the architecture; the orchestrator routes accepted findings to its owner. Do not approve/commit.