"""Behavioral tests for the Copilot SDLC hook adapter."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

from copilot_hook import gate_problems, git_subcommands, guard, remote_action  # noqa: E402


class CommandParsingTests(unittest.TestCase):
    def test_git_mutations_are_found_through_shell_wrappers(self):
        self.assertEqual(git_subcommands('git -C "a b" status --short && git log -1'), ["status", "log"])
        self.assertEqual(git_subcommands('bash -c "git add . && git commit -m x"'), ["add", "commit"])

    def test_remote_actions_are_distinguished_from_reads(self):
        for command in ("git push", "gh pr create --title x", "gh -R o/r pr merge 3",
                        "gh api repos/o/r/pulls -X POST", "gh api repos/o/r/issues -f title=x"):
            with self.subTest(command=command):
                self.assertIsNotNone(remote_action(command))
        for command in ("git status", "git commit -m local", "gh pr view 3", "gh api repos/o/r/pulls",
                        "git stash push -m local"):
            with self.subTest(command=command):
                self.assertIsNone(remote_action(command))


class GuardTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / ".github").mkdir()
        shutil.copy(REPO / ".github" / "sdlc-pipeline.json", self.root / ".github")

    def tearDown(self):
        self.temp.cleanup()

    def event(self, tool, args, agent="requirements-analyst"):
        return {"tool_name": tool, "tool_input": args, "agent_type": agent, "session_id": "test"}

    def test_phase_agents_are_limited_to_their_write_scope(self):
        own = self.root / "docs/sdlc/SHOP-1/01-requirements/requirements.md"
        other = self.root / "README.md"
        self.assertIsNone(guard(self.event("Write", {"file_path": str(own), "content": "status: Draft"}), self.root))
        self.assertIn("outside its configured scope", guard(
            self.event("Edit", {"file_path": str(other), "new_string": "x"}), self.root))

    def test_phase_agents_cannot_approve_or_change_git_state(self):
        own = self.root / "docs/sdlc/SHOP-1/01-requirements/requirements.md"
        self.assertIn("approval metadata", guard(
            self.event("Write", {"file_path": str(own), "content": "status: Approved"}), self.root))
        self.assertIn("may not change Git state", guard(
            self.event("Bash", {"command": "git add . && git commit -m x"}), self.root))

    def test_implementer_can_write_code_but_reviewer_cannot(self):
        code = self.root / "shop/app.py"
        self.assertIsNone(guard(self.event("Write", {"file_path": str(code)}, "implementer"), self.root))
        self.assertIn("outside its configured scope", guard(
            self.event("Edit", {"file_path": str(code)}, "code-reviewer"), self.root))

    def test_remote_actions_require_the_orchestrator_and_complete_gate(self):
        denied = guard(self.event("Bash", {"command": "git push"}), self.root)
        self.assertIn("may not run remote action", denied)
        denied = guard(self.event("Bash", {"command": "git push"}, "sdlc-orchestrator"), self.root)
        self.assertIn("not a Git checkout", denied)
        self.assertIn("not a Git checkout", gate_problems(self.root))


class HookLoggingTests(unittest.TestCase):
    def test_post_hook_logs_minimal_tool_target_for_active_phase(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            active = root / ".github/logs/active"
            active.mkdir(parents=True)
            (active / "pending-run.json").write_text(json.dumps({
                "run": "run", "phase": "requirements", "story": "SHOP-1", "started": "2026-12-10T00:00:00+00:00"
            }), encoding="utf-8")
            payload = {
                "session_id": "session", "timestamp": "2026-12-10T00:00:01Z",
                "tool_name": "Bash", "tool_input": {"command": "python scripts/read_story.py story.docx --token secret"},
                "agent_type": "requirements-analyst",
            }
            result = subprocess.run(
                [sys.executable, str(REPO / "scripts/copilot_hook.py"), "post", "--root", str(root)],
                input=json.dumps(payload), text=True, capture_output=True, check=True,
            )
            self.assertEqual(result.stdout.strip(), "{}")
            log = (root / ".github/logs/tool-usage.jsonl").read_text(encoding="utf-8")
            [entry] = [json.loads(line) for line in log.splitlines()]
            self.assertEqual((entry["phase"], entry["story"], entry["run"]), ("requirements", "SHOP-1", "run"))
            self.assertEqual(entry["target"], "python scripts/read_story.py")
            self.assertNotIn("secret", log)


if __name__ == "__main__":
    unittest.main()