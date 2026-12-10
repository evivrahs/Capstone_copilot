---
description: "Apply the SDLC artifact conventions to story requirements, design, plans, reviews, verification, and pull-request documents."
applyTo: "docs/sdlc/**/*.md"
---

# SDLC Artifact Rules

- Keep the front matter valid YAML and preserve `story_id`, `phase`, `status`, `version`, `inputs`, `prepared_by`, and `open_questions` where applicable.
- New or revised documents start as `status: Draft`; increment the version for a material revision and record exact input document versions.
- Never write approval fields until the orchestrator receives explicit user approval for the current version.
- Number requirements as `FR-n`, `NFR-n`, `BR-n`, and `AC-n`; architecture elements as `C-n`, `IF-n`, `DD-n`, and `T-n`; design-review findings as `DR-n`; code-review findings as `CR-n`; verification defects as `VD-n`.
- Keep conclusions evidence-based. Distinguish confirmed behavior, assumptions, open questions, and items not verified.
- Preserve existing phase folder and filename conventions from `.github/sdlc-pipeline.json`.