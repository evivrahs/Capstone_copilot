---
name: requirements
description: "Turn a Jira or Confluence export, Word document, or pasted story into clarified, testable, traceable requirements with a source copy and approval-ready report."
user-invocable: true
---

Read `template.md`. Preserve the source text unchanged in `01-requirements/source/`. Use `python scripts/read_story.py <path>` for supported files. Ask only questions that materially affect scope, rules, data, errors, integrations, or acceptance; stop after three rounds. Record answers, assumptions, and unresolved questions separately. Assign stable FR, NFR, BR, and AC IDs; make ACs Given/When/Then and testable. Do not approve or commit.