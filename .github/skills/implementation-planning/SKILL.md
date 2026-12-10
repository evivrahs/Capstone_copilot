---
name: implementation-planning
description: "Create a prioritized, dependency-ordered implementation plan from approved architecture, acceptance tests, and design-review findings."
user-invocable: true
---

Read `template.md` and approved requirements, architecture, and design review. Break work into small IT-n tasks in dependency order; mark blocked tasks and prerequisites explicitly. Every task names files, tests, dependencies, and a definition of done. Include runnable milestones, exact install/test commands, tests for every AC, and disposition of each non-Note DR finding. Run `python scripts/trace_check.py <STORY-ID> --plan`; fix coverage gaps. Do not write code or approve/commit.