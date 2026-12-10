---
name: verification
description: "Independently verify every acceptance criterion, business rule, NFR, review finding, automated test, and SDLC document-quality requirement."
user-invocable: true
---

Read `template.md` and all approved inputs. Run the exact documented unit/integration suite and inspect whether each test proves its named behavior. Verify each AC, BR, NFR, and actionable CR finding with evidence; use Pass, Fail, or Not verified. Add narrowly scoped checks only under this phase's `checks/`. Validate document sections, front matter, traceability, and PR-body requirements where applicable. Never mark untested items Pass or approve/commit.