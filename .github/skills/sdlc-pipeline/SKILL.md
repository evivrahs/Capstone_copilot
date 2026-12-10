---
name: sdlc-pipeline
description: "Coordinate the eight-phase software delivery lifecycle with Copilot custom agents, explicit human approvals, traceability, tool-usage reports, commits, verification, and PR preparation."
user-invocable: true
---

# SDLC Pipeline

Use this workflow for a new or existing story. The phase configuration is `.github/sdlc-pipeline.json`; phase documents and generated reports live under `docs/sdlc/<STORY-ID>/`.

## Run

1. Read or resume the story, then run `python scripts/sdlc_status.py <STORY-ID> --json`.
2. Start the selected phase's audit window with `python scripts/tool_usage.py start --phase <id> --story <STORY-ID>`.
3. Invoke only the configured phase agent; pass it the approved inputs and ask it to follow its named skill.
4. Validate scope, traceability, tests, and output. Present the draft and evidence to the human.
5. Wait for explicit approval. Only then write approval metadata, produce the usage summary/report, and run `finish --keep-active`; commit only that phase's approved artifacts. The successful Copilot post-tool hook clears its active marker after commit.
6. Re-check status and stale inputs before each next phase. Ask before proceeding.
7. In phase 8, prepare the required PR body, request approval, then let the human decide whether to open or merge the PR.

## Phases

Requirements → Architecture → Design review → Implementation planning → Implementation → Code review → Verify → Pull request.

Never invent approval, test results, connector access, user identity, or a successful remote action. Stop and surface blockers instead of bypassing a guardrail.