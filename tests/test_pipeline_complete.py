"""Tests that the Copilot pipeline phases, artifacts, and helpers agree."""

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

from pr_body import PullRequestDocError, pull_request  # noqa: E402
from sdlc_lib import front_matter, front_matter_list, load_pipeline  # noqa: E402
from trace_check import check_plan, check_tests  # noqa: E402

CONFIG = load_pipeline(REPO)


class PipelineCompleteTests(unittest.TestCase):
    def test_every_phase_has_its_copilot_agent_skill_and_template(self):
        self.assertEqual([p["number"] for p in CONFIG["phases"]], list(range(1, 9)))
        for phase in CONFIG["phases"]:
            with self.subTest(phase=phase["id"]):
                agent_path = REPO / ".github" / "agents" / f"{phase['agent']}.agent.md"
                agent = agent_path.read_text(encoding="utf-8")
                metadata = front_matter(agent)
                self.assertEqual(metadata["name"], phase["agent"])
                self.assertTrue(metadata["description"])
                self.assertIn(f".github/skills/{phase['skill']}/SKILL.md", agent)
                self.assertIn(f"{phase['folder']}/", agent)

                skill_dir = REPO / ".github" / "skills" / phase["skill"]
                skill = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
                self.assertEqual(front_matter(skill)["name"], phase["skill"])
                self.assertTrue(front_matter(skill)["description"])
                self.assertIn("template.md", skill)

                template = front_matter((skill_dir / "template.md").read_text(encoding="utf-8"))
                self.assertEqual(template["phase"], phase["id"])
                self.assertEqual(template["status"], "Draft")
                self.assertEqual(template["approved_by"], "null")

    def test_orchestrator_prompts_and_hooks_are_discoverable(self):
        agent = (REPO / ".github/agents/sdlc-orchestrator.agent.md").read_text(encoding="utf-8")
        metadata = front_matter(agent)
        self.assertEqual(metadata["name"], "sdlc-orchestrator")
        self.assertEqual(metadata["user-invocable"], "true")
        self.assertEqual(front_matter_list(agent, "agents"), [phase["agent"] for phase in CONFIG["phases"]])
        self.assertIn("--keep-active", agent)

        for prompt_name in ("sdlc", "sdlc-status"):
            prompt = (REPO / ".github/prompts" / f"{prompt_name}.prompt.md").read_text(encoding="utf-8")
            self.assertEqual(front_matter(prompt)["agent"], "sdlc-orchestrator")
            self.assertIn("${input:", prompt)

        hooks = json.loads((REPO / ".github/hooks/sdlc.json").read_text(encoding="utf-8"))
        self.assertEqual(hooks["version"], 1)
        self.assertEqual(set(hooks["hooks"]), {"PreToolUse", "PostToolUse"})
        for entries in hooks["hooks"].values():
            self.assertIn("scripts/copilot_hook.py", entries[0]["powershell"])
            self.assertIn("scripts/copilot_hook.py", entries[0]["bash"])
        self.assertTrue(all(phase["required_before_remote"] for phase in CONFIG["phases"]))

    def test_pull_request_template_covers_capstone_deliverables(self):
        template = (REPO / ".github/skills/pull-request/template.md").read_text(encoding="utf-8")
        for heading in ("Summary", "Changes Made", "Changelog", "Test Evidence", "Known Limitations",
                        "Reviewer Checklist"):
            with self.subTest(heading=heading):
                self.assertIn(f"## {heading}", template)

    def test_review_phases_name_a_real_earlier_phase(self):
        ids = [p["id"] for p in CONFIG["phases"]]
        for phase in CONFIG["phases"]:
            if "reviews" in phase:
                self.assertLess(ids.index(phase["reviews"]), ids.index(phase["id"]))
        self.assertEqual([p["id"] for p in CONFIG["phases"] if p.get("opens_pull_request")], ["pull-request"])

    def test_later_templates_list_every_earlier_phase_as_input(self):
        phases = CONFIG["phases"]
        for i, phase in enumerate(phases[2:], start=2):
            text = (REPO / ".github" / "skills" / phase["skill"] / "template.md").read_text(encoding="utf-8")
            inputs = [item.split(" v")[0] for item in front_matter_list(text, "inputs")]
            expected = [f"{p['folder']}/{p['document']}" for p in phases[:i]]
            self.assertEqual(inputs, expected, phase["id"])


REQUIREMENTS = "| AC-1 | a |\n| AC-2 | b |\n| AC-3 | c |\n"
ARCHITECTURE = "| C-1 | x |\n| C-2 | y |\n### IF-1: z\n| T-1 | w |\n| T-2 | v |\n"
REVIEW = "| ID | Severity |\n| DR-1 | Major | x |\n| DR-2 | Note | y |\n| DR-3 | Minor | z |\n"
PLAN = "| IT-1 | build | T-1, C-1, IF-1 | AC-1, AC-2 |\n| DR-1 | Major | IT-1 |\n"


class PlanAndTestCheckTests(unittest.TestCase):
    def test_plan_check(self):
        result = check_plan(REQUIREMENTS, ARCHITECTURE, REVIEW, PLAN)
        self.assertEqual(result["design_not_in_plan"], ["C-2", "T-2"])
        self.assertEqual(result["acceptance_criteria_not_in_plan"], ["AC-3"])
        self.assertEqual(result["review_findings_not_in_plan"], ["DR-3"])  # DR-2 is a Note

    def test_test_check_finds_ac_ids_in_test_files_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            shop = Path(tmp)
            (shop / "tests").mkdir()
            (shop / "tests" / "test_cards.py").write_text(
                'def test_save_card_ac1():\n    """AC-2: list"""\n', encoding="utf-8")
            (shop / "app.py").write_text("# AC-3 is handled here, but this isn't a test\n", encoding="utf-8")
            (shop / ".venv").mkdir()
            (shop / ".venv" / "test_vendor.py").write_text("# AC-3\n", encoding="utf-8")
            result = check_tests(REQUIREMENTS, shop)
        self.assertEqual(result["test_files"], 1)
        self.assertEqual(result["acceptance_criteria_without_a_test"], ["AC-3"])


PR_DOC = """---
story_id: SHOP-1
phase: pull-request
status: {status}
version: "1.0"
pr_title: "SHOP-1: Save cards"
head: "sdlc/SHOP-1"
base: "main"
---

# Pull request

<!-- pr-body -->
## Summary

- Customers can save a card with an approval-backed workflow.

## Changes Made

- `shop/cards.py`: adds saved-card behavior.

## Test Evidence

- `python -m unittest`: passed.

## Known Limitations

- No external payment gateway integration.

## Reviewer Checklist

- [ ] Check acceptance criteria.
- [ ] Review tests and security.
<!-- /pr-body -->

## Change history
"""


class PrBodyTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / ".github").mkdir()
        shutil.copy(REPO / ".github" / "sdlc-pipeline.json", self.root / ".github")
        self.doc = self.root / "docs/sdlc/SHOP-1/08-pull-request/pull-request.md"
        self.doc.parent.mkdir(parents=True)

    def tearDown(self):
        self._tmp.cleanup()

    def test_extracts_the_approved_title_and_body(self):
        self.doc.write_text(PR_DOC.format(status="Approved"), encoding="utf-8")
        pr = pull_request("SHOP-1", self.root)
        self.assertEqual((pr["title"], pr["head"], pr["base"]), ("SHOP-1: Save cards", "sdlc/SHOP-1", "main"))
        self.assertIn("## Summary", pr["body"])
        self.assertIn("## Changes Made", pr["body"])
        self.assertIn("## Test Evidence", pr["body"])
        self.assertIn("## Known Limitations", pr["body"])
        self.assertIn("## Reviewer Checklist", pr["body"])
        out = self.root / "body.md"
        cli = subprocess.run([sys.executable, str(REPO / "scripts" / "pr_body.py"), "SHOP-1",
                              "--out", str(out), "--root", str(self.root)], capture_output=True, text=True)
        self.assertEqual(cli.returncode, 0, cli.stderr)
        self.assertEqual(cli.stdout.strip(), "SHOP-1: Save cards")
        self.assertNotIn("Change history", out.read_text(encoding="utf-8"))

    def test_refuses_a_draft_or_a_missing_body(self):
        self.doc.write_text(PR_DOC.format(status="Draft"), encoding="utf-8")
        with self.assertRaisesRegex(PullRequestDocError, "not Approved"):
            pull_request("SHOP-1", self.root)
        self.doc.write_text(re.sub(r"<!-- /?pr-body -->", "", PR_DOC.format(status="Approved")), encoding="utf-8")
        with self.assertRaisesRegex(PullRequestDocError, "pr-body markers"):
            pull_request("SHOP-1", self.root)
        with self.assertRaisesRegex(PullRequestDocError, "doesn't exist"):
            pull_request("SHOP-2", self.root)


if __name__ == "__main__":
    unittest.main()
