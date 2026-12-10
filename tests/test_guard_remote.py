"""Tests for the Copilot SDLC remote-publication guard."""

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CONFIG = json.loads((REPO / ".github" / "sdlc-pipeline.json").read_text(encoding="utf-8"))
import sys
sys.path.insert(0, str(REPO / "scripts"))

from copilot_hook import gate_problems, guard, remote_action  # noqa: E402
from sdlc_lib import document_path, front_matter  # noqa: E402


REQUIRED = [phase for phase in CONFIG["phases"] if phase.get("required_before_remote")]


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True)


class RemoteActionTests(unittest.TestCase):
    def test_remote_mutations_are_detected_but_local_reads_are_not(self):
        blocked = [
            "git push", "git -C repo push --force", 'bash -c "git push"',
            "gh pr create --draft --title x", "gh -R owner/repo pr merge 3",
            "gh issue comment 5 --body hi", "gh release create v1",
            "gh api repos/o/r/pulls -X POST", "gh api --method=delete repos/o/r",
            "gh api repos/o/r/issues -f title=x",
        ]
        allowed = ["git status", "git commit -m local", "git stash push -m wip", "gh pr view 3",
                   "gh pr list", "gh api repos/o/r/pulls", "python scripts/read_story.py story.docx"]
        for command in blocked:
            with self.subTest(command=command):
                self.assertIsNotNone(remote_action(command))
        for command in allowed:
            with self.subTest(command=command):
                self.assertIsNone(remote_action(command))


class GateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "config", "user.email", "test@example.com")
        git(self.root, "config", "user.name", "Test")
        (self.root / ".github").mkdir()
        shutil.copy(REPO / ".github" / "sdlc-pipeline.json", self.root / ".github")
        git(self.root, "add", ".github/sdlc-pipeline.json")
        git(self.root, "commit", "-q", "-m", "pipeline config")
        git(self.root, "switch", "-q", "-c", "sdlc/SHOP-1")

    def tearDown(self):
        self.temp.cleanup()

    def write_required_docs(self, status="Approved"):
        for phase in REQUIRED:
            path = self.root / document_path(CONFIG, "SHOP-1", phase)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"---\nstatus: {status}\nversion: 1.0\n---\n# {phase['id']}\n", encoding="utf-8")

    def commit_docs(self):
        git(self.root, "add", "docs/sdlc/SHOP-1")
        git(self.root, "commit", "-q", "-m", "approved phase artifacts")

    def test_wrong_branch_is_blocked(self):
        git(self.root, "switch", "-q", "main")
        self.assertIn("not sdlc/", "\n".join(gate_problems(self.root)))

    def test_missing_and_unapproved_phases_are_blocked(self):
        phase = REQUIRED[0]
        path = self.root / document_path(CONFIG, "SHOP-1", phase)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("---\nstatus: Draft\n---\n", encoding="utf-8")
        self.commit_docs()
        problems = "\n".join(gate_problems(self.root))
        self.assertIn("01-requirements/requirements.md has status 'Draft', not Approved", problems)
        self.assertIn("02-architecture/architecture.md does not exist", problems)
        self.assertIn("05-implementation/implementation.md does not exist", problems)
        self.assertIn("08-pull-request/pull-request.md does not exist", problems)

    def test_uncommitted_artifacts_are_blocked(self):
        self.write_required_docs()
        self.assertTrue(all("uncommitted changes" in problem for problem in gate_problems(self.root)))

    def test_all_approved_committed_phases_allow_orchestrator_publish(self):
        self.write_required_docs()
        self.commit_docs()
        self.assertEqual(gate_problems(self.root), [])
        event = {"tool_name": "Bash", "tool_input": {"command": "git push -u origin HEAD"},
                 "agent_type": "sdlc-orchestrator"}
        self.assertIsNone(guard(event, self.root))

    def test_phase_commit_requires_approved_document_and_only_scoped_files(self):
        requirements = CONFIG["phases"][0]
        document = self.root / document_path(CONFIG, "SHOP-1", requirements)
        document.parent.mkdir(parents=True, exist_ok=True)
        document.write_text("---\nstatus: Approved\n---\n# Requirements\n", encoding="utf-8")
        report = self.root / "docs/sdlc/SHOP-1/reports/01-requirements.md"
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text("# Usage report\n", encoding="utf-8")
        active = self.root / ".github/logs/active"
        active.mkdir(parents=True)
        (active / "pending-run.json").write_text(json.dumps({
            "run": "run", "phase": "requirements", "story": "SHOP-1", "session_id": "s1"
        }), encoding="utf-8")
        git(self.root, "add", "docs/sdlc/SHOP-1")
        event = {"tool_name": "Bash", "tool_input": {"command": "git commit -m requirements"},
                 "agent_type": "sdlc-orchestrator", "session_id": "s1"}
        self.assertIsNone(guard(event, self.root))

        unrelated = self.root / "README.md"
        unrelated.write_text("unrelated\n", encoding="utf-8")
        git(self.root, "add", "README.md")
        self.assertIn("outside its scope", guard(event, self.root))

    def test_phase_config_cannot_be_weakened_on_story_branch(self):
        path = self.root / ".github/sdlc-pipeline.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        for phase in data["phases"]:
            phase["required_before_remote"] = False
        path.write_text(json.dumps(data), encoding="utf-8")
        self.assertIn("uncommitted changes", "\n".join(gate_problems(self.root)))
        git(self.root, "add", ".github/sdlc-pipeline.json")
        git(self.root, "commit", "-q", "-m", "weaken gate")
        self.assertIn("differs from the base branch", "\n".join(gate_problems(self.root)))

    def test_gate_requires_config_and_a_git_checkout(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / ".github").mkdir()
            shutil.copy(REPO / ".github" / "sdlc-pipeline.json", root / ".github")
            self.assertIn("not a Git checkout", gate_problems(root))
        (self.root / ".github/sdlc-pipeline.json").unlink()
        self.assertIn("cannot read", gate_problems(self.root)[0])


class FrontMatterTests(unittest.TestCase):
    def test_reads_only_closed_front_matter_scalars(self):
        text = '---\nstatus: "Approved" # note\nversion: 1.1\ntools_used:\n  - tool: Bash\n---\n# Doc\n'
        self.assertEqual(front_matter(text)["status"], "Approved")
        self.assertEqual(front_matter(text)["version"], "1.1")
        self.assertNotIn("tool", front_matter(text))
        self.assertEqual(front_matter("# Doc\nstatus: Approved\n"), {})
        self.assertEqual(front_matter("---\nstatus: Approved\n# not closed\n"), {})


if __name__ == "__main__":
    unittest.main()
