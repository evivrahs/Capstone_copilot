"""Tests for Copilot hook logging and generated phase-usage reports."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "tool_usage.py"
HOOK = REPO / "scripts" / "copilot_hook.py"
sys.path.insert(0, str(REPO / "scripts"))

from tool_usage import build_section, phase_window, read_log, summarise, to_yaml  # noqa: E402

DOC = "docs/sdlc/SHOP-1/01-requirements/requirements.md"
REPORT = "docs/sdlc/SHOP-1/reports/01-requirements.md"
OVERVIEW = "docs/sdlc/SHOP-1/reports/README.md"


class RepoTestCase(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / ".github").mkdir()
        shutil.copy(REPO / ".github" / "sdlc-pipeline.json", self.root / ".github")
        self.log = self.root / ".github" / "logs" / "tool-usage.jsonl"

    def tearDown(self):
        self.temp.cleanup()

    def cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.root), *args],
                              capture_output=True, text=True)

    def hook(self, event, tool, tool_input=None, session="s1", agent=None, timestamp="2026-12-10T10:00:00Z"):
        payload = {
            "session_id": session,
            "timestamp": timestamp,
            "tool_name": tool,
            "tool_input": tool_input or {},
        }
        if agent:
            payload["agent_type"] = agent
        return subprocess.run(
            [sys.executable, str(HOOK), event, "--root", str(self.root)],
            input=json.dumps(payload), text=True, capture_output=True,
        )

    def start(self, session="s1", story="SHOP-1", phase="requirements"):
        args = ["start", "--phase", phase]
        if story:
            args += ["--story", story]
        self.assertEqual(self.cli(*args).returncode, 0)
        result = self.hook("post", "Bash", {"command": "python scripts/tool_usage.py start"}, session=session)
        self.assertEqual(result.returncode, 0, result.stderr)

    def write_doc(self, status="Draft", version="1.0"):
        path = self.root / DOC
        path.parent.mkdir(parents=True, exist_ok=True)
        approval = "approved_by: Reviewer\napproved_on: 2026-12-10\n" if status == "Approved" else ""
        path.write_text(
            f"---\nstory_id: SHOP-1\nstatus: {status}\nversion: \"{version}\"\n{approval}---\n# Requirements\n",
            encoding="utf-8",
        )

    def entries(self):
        return read_log(self.log)


class UsageWindowTests(RepoTestCase):
    def test_report_discloses_unavailable_nested_agent_and_file_events(self):
        calls = [
            {"ts": "2026-12-10T10:00:00+00:00", "tool": "apply_patch", "target": "",
             "agent_type": "orchestrator"},
            {"ts": "2026-12-10T10:00:01+00:00", "tool": "runSubagent", "target": "",
             "agent_type": "orchestrator"},
        ]
        section, _ = build_section(calls, {"version": "1.0", "status": "Draft"})
        self.assertIn("Question-tool calls", section)
        self.assertIn("No file paths were captured in the tool-usage log", section)
        self.assertIn("file list is incomplete", section)
        self.assertIn("nested agent tool calls were not present", section)
        self.assertIn("Conversational clarification turns are not counted", section)

    def test_phase_window_and_summary_are_scoped_and_skip_blocked_calls(self):
        self.start()
        self.hook("post", "Write", {"file_path": str(self.root / DOC)}, agent="requirements-analyst")
        blocked = self.hook("pre", "Bash", {"command": "git commit -m x"}, agent="requirements-analyst")
        self.assertIn('"permissionDecision": "deny"', blocked.stdout)
        entries = self.entries()
        calls, event = phase_window(entries, "SHOP-1", "requirements")
        self.assertEqual(len(calls), 3)
        self.assertIsNone(event)
        usage = summarise(calls)
        yaml = to_yaml(usage)
        self.assertIn('tools_used_source: "tool-usage log"', yaml)
        self.assertIn("requirements-analyst", yaml)
        self.assertNotIn("git commit", yaml)
        self.assertEqual(sum(item["calls"] for item in usage.values()), 2)

    def test_a_new_run_after_approval_is_a_new_version_window(self):
        self.start()
        self.hook("post", "Write", {"file_path": str(self.root / DOC)}, agent="requirements-analyst")
        self.write_doc("Approved", "1.0")
        self.assertEqual(self.cli("finish", "--story", "SHOP-1", "--phase", "requirements").returncode, 0)
        self.start(session="s2")
        self.hook("post", "Edit", {"file_path": str(self.root / DOC)}, session="s2", agent="requirements-analyst")
        version_one, approval = phase_window(self.entries(), "SHOP-1", "requirements", "1.0")
        current, current_approval = phase_window(self.entries(), "SHOP-1", "requirements")
        self.assertEqual(approval["approved_by"], "Reviewer")
        self.assertIsNone(current_approval)
        self.assertEqual([entry["tool"] for entry in current], ["Bash", "Edit"])
        self.assertEqual(len(version_one), 2)


class ReportTests(RepoTestCase):
    def test_finish_writes_tools_yaml_report_and_overview(self):
        self.start()
        self.hook("post", "Write", {"file_path": str(self.root / DOC)}, agent="requirements-analyst")
        self.hook("post", "AskUserQuestion", {"questions": [{}, {}]})
        blocked = self.hook("pre", "Bash", {"command": "git commit -m x"}, agent="requirements-analyst")
        self.assertIn('\"permissionDecision\": \"deny\"', blocked.stdout)
        self.write_doc("Approved")

        summary = self.cli("summary", "--story", "SHOP-1", "--phase", "requirements")
        self.assertEqual(summary.returncode, 0, summary.stderr)
        self.assertIn("requirements-analyst", summary.stdout)
        result = self.cli("finish", "--story", "SHOP-1", "--phase", "requirements")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.split(), [REPORT, OVERVIEW])
        report = (self.root / REPORT).read_text(encoding="utf-8")
        self.assertIn("## Version 1.0: approved on 2026-12-10 by Reviewer", report)
        self.assertIn("Blocked by guardrails", report)
        self.assertIn("copilot_hook:", report)
        self.assertIn("Question-tool calls", report)
        overview = (self.root / OVERVIEW).read_text(encoding="utf-8")
        self.assertIn("1. requirements", overview)
        self.assertFalse(list((self.log.parent / "active").glob("*.json")))

    def test_finish_refuses_unapproved_document_and_empty_log(self):
        self.start()
        self.write_doc("Draft")
        result = self.cli("finish", "--story", "SHOP-1", "--phase", "requirements")
        self.assertEqual(result.returncode, 1)
        self.assertIn("not Approved", result.stderr)
        self.write_doc("Approved")
        self.log.unlink()
        result = self.cli("finish", "--story", "SHOP-1", "--phase", "requirements")
        self.assertEqual(result.returncode, 1)
        self.assertIn("no tool calls logged", result.stderr)

    def test_orchestrated_finish_keeps_marker_until_successful_commit(self):
        self.start()
        self.hook("post", "Write", {"file_path": str(self.root / DOC)}, agent="requirements-analyst")
        self.write_doc("Approved")
        result = self.cli("finish", "--story", "SHOP-1", "--phase", "requirements", "--keep-active")
        self.assertEqual(result.returncode, 0, result.stderr)
        markers = list((self.log.parent / "active").glob("*.json"))
        self.assertEqual(len(markers), 1)

        committed = self.hook("post", "Bash", {"command": "git commit -m requirements"}, agent="sdlc-orchestrator")
        self.assertEqual(committed.returncode, 0, committed.stderr)
        self.assertFalse(list((self.log.parent / "active").glob("*.json")))
        self.assertEqual(self.entries()[-1]["tool"], "Bash")


if __name__ == "__main__":
    unittest.main()
