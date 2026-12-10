# Agentic SDLC Pipeline

- Use `.github/sdlc-pipeline.json` as the source of truth for phase order, documents, agents, and write scopes.
- Start or resume work through the `sdlc-orchestrator` agent or the `/sdlc` prompt. Run one phase at a time and stop at every human approval gate.
- Phase agents draft and report; they never approve documents, commit, push, create or merge pull requests, or claim a check passed without running it.
- Only record `status: Approved`, `approved_by`, and `approved_on` after the user explicitly approves that exact phase version. Record the user's name as supplied; do not infer it.
- Do not begin a dependent phase until its required inputs are approved. Re-run downstream work when its recorded input versions are stale.
- Keep story artifacts under `docs/sdlc/<STORY-ID>/`. Keep product implementation changes inside the configured implementation scope.
- Use `scripts/trace_check.py`, `scripts/sdlc_status.py`, `scripts/tool_usage.py`, and `scripts/pr_body.py` where applicable. Report command failures and gaps accurately.
- Never include secrets, tokens, private keys, or full sensitive command arguments in reports or tool-usage logs.
- A prepared pull request is not a merged release. Stop after creating or preparing the PR and leave merge approval to a human reviewer.