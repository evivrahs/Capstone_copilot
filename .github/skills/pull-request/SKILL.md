---
name: pull-request
description: "Prepare an evidence-backed SDLC pull request with summary, changed files, test output, limitations, and a reviewer checklist."
user-invocable: true
---

Read `template.md` and the final approved phase documents. Confirm prerequisites and branch status with `python scripts/sdlc_status.py <STORY-ID>`. Inspect the actual diff and copy only real test/CI evidence. Include Summary, Changes Made, Changelog, Test Evidence, Known Limitations, and an unchecked Reviewer Checklist. Explicitly list Not Found and Not verified items; do not claim clean results without evidence. Keep the body inside the `pr-body` markers so `scripts/pr_body.py` can validate it. Prepare only; request human approval before opening. Never merge.