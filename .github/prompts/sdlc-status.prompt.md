---
name: sdlc-status
description: "Show the current phase, document version, approval, report, stale inputs, and next action for a story."
agent: sdlc-orchestrator
argument-hint: "Story ID, for example SHOP-151"
---

Run `python scripts/sdlc_status.py ${input:story-id}` and summarize the result. Do not edit files, start an agent, or change approvals.