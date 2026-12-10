---
name: code-review
description: "Review implementation code against approved requirements and design, prioritizing correctness, security, error handling, edge cases, tests, clarity, and dependency risks."
user-invocable: true
---

Read `template.md` and approved requirements, architecture, plan, and implementation report. Inspect the actual diff; run tests and `python scripts/trace_check.py <STORY-ID> --tests shop/` when appropriate. Findings come first, ordered by severity, with file/line evidence, impact, and a fix. Check correctness, input validation/secrets, errors, missing-field and not-found cases, test quality, duplication/readability, dependencies, and performance. Do not change product code or approve/commit.