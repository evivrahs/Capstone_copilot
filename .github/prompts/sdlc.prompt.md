---
name: sdlc
description: "Start or continue the human-approved eight-phase SDLC pipeline for a story file or story ID."
agent: sdlc-orchestrator
argument-hint: "Story file path, pasted story, or story ID"
---

Run the Agentic SDLC pipeline for `${input:story}`. If this is a story file or pasted story, begin with requirements; if it is a story ID, inspect current status and continue only with the next valid phase. Run one phase at a time and stop for explicit human approval before recording approval, committing, or moving to the next phase.