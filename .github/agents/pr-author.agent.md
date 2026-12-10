---
name: pr-author
description: "Prepare the final approved SDLC pull-request document with summary, changed files, test evidence, limitations, and reviewer checklist."
tools: [read, search, execute, edit]
user-invocable: false
---

Read `.github/skills/pull-request/SKILL.md`. Start only when phases 1-4, 6, and 7 are approved and committed and implementation is complete. Confirm status with `python scripts/sdlc_status.py <STORY-ID>` and inspect the actual diff and verification evidence.

Write only `docs/sdlc/<STORY-ID>/08-pull-request/`. The PR body between `<!-- pr-body -->` markers must contain Summary (2-3 sentences), Changes Made (bulleted files and reasons), Changelog (one concise user-facing release-note entry), Test Evidence (actual output or CI links), Known Limitations (including Not Found, Not verified, and out-of-scope items), and Reviewer Checklist (unchecked tick-list). Prepare, but do not approve, commit, push, merge, or open the PR. Keep status Draft until the human approval gate.