---
story_id: <STORY-ID>
title: "<story title>"
phase: pull-request
status: Draft
version: "1.0"
inputs:
  - "01-requirements/requirements.md v<version>"
  - "02-architecture/architecture.md v<version>"
  - "03-design-review/design-review.md v<version>"
  - "04-implementation-plan/implementation-plan.md v<version>"
  - "05-implementation/implementation.md v<version>"
  - "06-review/code-review.md v<version>"
  - "07-verify/verification-report.md v<version>"
pr_title: "<STORY-ID>: <short title>"
head: "sdlc/<STORY-ID>"
base: "main"
prepared_by: pr-author
approved_by: null
approved_on: null
---

# Pull request: <STORY-ID>

<!-- pr-body -->
## Summary

<2-3 sentences describing what was built and why.>

## Changes Made

- `<path>`: <reason>

## Changelog

- <concise user-facing release-note entry>

## Test Evidence

<Actual test output or CI result links.>

## Known Limitations

<Not verified items, known issues, and out-of-scope work; write None only when confirmed.>

## Reviewer Checklist

- [ ] Confirm requirements and acceptance criteria are met.
- [ ] Review security, validation, and error handling.
- [ ] Review tests and verification evidence.
- [ ] Confirm known limitations are acceptable.
<!-- /pr-body -->