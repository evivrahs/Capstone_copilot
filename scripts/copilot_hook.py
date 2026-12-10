#!/usr/bin/env python3
"""Copilot hook adapter for SDLC scope checks and privacy-safe usage logging."""

from __future__ import annotations

import argparse
import json
import re
import shlex
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sdlc_lib import REPO, PipelineConfigError, document_path, front_matter, load_pipeline, reports_dir  # noqa: E402

LOG_REL = Path(".github") / "logs" / "tool-usage.jsonl"
PHASE_AGENTS = {
    "requirements-analyst", "architect", "design-reviewer", "planner",
    "implementer", "code-reviewer", "verifier", "pr-author",
}
MUTATING_GIT = {
    "add", "am", "apply", "branch", "checkout", "cherry-pick", "clean", "commit", "commit-tree",
    "merge", "mv", "pull", "push", "rebase", "reset", "restore", "rm", "switch", "tag", "update-ref",
}


def _tokens(command: str) -> list[str]:
    try:
        return shlex.split(command, posix=True)
    except ValueError:
        return re.findall(r'"[^"]*"|\S+', command)


def git_subcommands(command: str) -> list[str]:
    """Find git subcommands, including simple shell -c wrappers."""
    tokens = _tokens(command)
    found: list[str] = []
    index = 0
    while index < len(tokens):
        token = tokens[index].lower()
        if token in {"bash", "sh", "pwsh", "powershell"} and index + 2 < len(tokens) and tokens[index + 1] in {"-c", "-Command"}:
            found.extend(git_subcommands(tokens[index + 2]))
            index += 3
            continue
        if Path(token).name not in {"git", "git.exe"}:
            index += 1
            continue
        cursor = index + 1
        while cursor < len(tokens):
            option = tokens[cursor]
            if option in {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}:
                cursor += 2
            elif option in {"--no-pager", "--bare", "--literal-pathspecs", "--no-optional-locks"}:
                cursor += 1
            elif option.startswith("-"):
                cursor += 1
            else:
                found.append(option.lower())
                break
        index += 1
    return found


def remote_action(command: str) -> str | None:
    """Identify commands that publish changes or mutate GitHub remotely."""
    git_commands = git_subcommands(command)
    if "push" in git_commands:
        return "git push"
    tokens = [token.lower() for token in _tokens(command)]
    for index, token in enumerate(tokens):
        if Path(token).name not in {"gh", "gh.exe"}:
            continue
        cursor = index + 1
        while cursor < len(tokens):
            if tokens[cursor] in {"-r", "--repo", "-h", "--hostname", "-p", "--profile"}:
                cursor += 2
            elif tokens[cursor].startswith("-"):
                cursor += 1
            else:
                break
        if tokens[cursor:cursor + 2] in (["pr", "create"], ["pr", "merge"], ["release", "create"]):
            return "gh " + " ".join(tokens[cursor:cursor + 2])
        if tokens[cursor:cursor + 2] == ["issue", "comment"]:
            return "gh issue comment"
        if tokens[cursor:cursor + 1] == ["api"]:
            api_tokens = tokens[cursor + 1:]
            if any(value in api_tokens for value in ("post", "patch", "put", "delete")) or any(
                value.startswith(("-x=", "--method=")) and value.split("=", 1)[1] not in {"get", "head"}
                for value in api_tokens
            ) or any(value in {"-f", "-F", "--field", "--raw-field"} for value in api_tokens):
                return "gh api mutation"
    return None


def _timestamp(payload: dict) -> str:
    value = payload.get("timestamp")
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value / 1000, timezone.utc).isoformat(timespec="seconds")
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc).isoformat(timespec="seconds")
        except ValueError:
            pass
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _agent(payload: dict) -> str:
    for key in ("agent_name", "agent_type", "agentName", "agentType"):
        value = payload.get(key)
        if isinstance(value, str) and value:
            return value
    return "orchestrator"


def _tool(payload: dict) -> tuple[str, dict]:
    tool = payload.get("tool_name", payload.get("toolName", "unknown"))
    args = payload.get("tool_input", payload.get("toolArgs", {}))
    if isinstance(args, str):
        try:
            args = json.loads(args)
        except ValueError:
            args = {"command": args}
    return str(tool), args if isinstance(args, dict) else {}


def _target(tool: str, args: dict, root: Path) -> str:
    path = next((args.get(key) for key in ("file_path", "filePath", "path", "notebook_path") if args.get(key)), None)
    if isinstance(path, str):
        try:
            return Path(path).resolve().relative_to(root.resolve()).as_posix()
        except (OSError, ValueError):
            return Path(path).name
    command = args.get("command")
    if isinstance(command, str):
        tokens = _tokens(command)
        if not tokens:
            return ""
        program = Path(tokens[0]).name
        if program.lower() in {"git", "git.exe"}:
            subs = git_subcommands(command)
            return f"git {subs[0]}" if subs else "git"
        if program.lower() in {"python", "python.exe", "python3", "node", "node.exe"} and len(tokens) > 1:
            return f"{program} {tokens[1]}"
        if program.lower() in {"bash", "sh", "pwsh", "powershell", "powershell.exe"}:
            return program
        return program
    if tool == "AskUserQuestion":
        questions = args.get("questions", [])
        return f"{len(questions)} question(s)" if isinstance(questions, list) else ""
    return ""


def _markers(root: Path, session_id: str) -> list[tuple[Path, dict]]:
    active = root / LOG_REL.parent / "active"
    matches = []
    for marker in active.glob("*.json") if active.is_dir() else []:
        try:
            data = json.loads(marker.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if data.get("session_id") in (None, session_id):
            data["session_id"] = session_id
            matches.append((marker, data))
    return matches


def _append(root: Path, payload: dict, blocked: str | None = None) -> None:
    session_id = str(payload.get("session_id", payload.get("sessionId", "")))
    if not session_id:
        return
    tool, args = _tool(payload)
    target = _target(tool, args, root)
    log = root / LOG_REL
    log.parent.mkdir(parents=True, exist_ok=True)
    for marker_path, marker in _markers(root, session_id):
        entry = {
            "ts": _timestamp(payload), "session": session_id, "tool": tool, "target": target,
            "agent_type": _agent(payload), "run": marker.get("run"),
            "phase": marker.get("phase"), "story": marker.get("story"),
        }
        if blocked:
            entry["blocked"] = blocked
        with log.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(json.dumps(entry, ensure_ascii=False) + "\n")
        command = args.get("command", "")
        committed_phase = (
            _agent(payload) == "sdlc-orchestrator"
            and tool in {"Bash", "PowerShell"}
            and isinstance(command, str)
            and "commit" in git_subcommands(command)
        )
        if committed_phase:
            marker_path.unlink(missing_ok=True)
        else:
            marker_path.write_text(json.dumps(marker), encoding="utf-8")


def _phase_for(agent: str, config: dict) -> dict | None:
    return next((phase for phase in config["phases"] if phase.get("agent") == agent), None)


def _story_for(args: dict, markers: list[tuple[Path, dict]]) -> str | None:
    for _, marker in markers:
        if marker.get("story"):
            return marker["story"]
    for key in ("file_path", "filePath", "path"):
        value = args.get(key)
        if isinstance(value, str):
            match = re.search(r"docs[\\/]sdlc[\\/]([^\\/]+)", value)
            if match:
                return match.group(1)
    return None


def _write_path(args: dict, root: Path) -> Path | None:
    value = next((args.get(key) for key in ("file_path", "filePath", "path", "notebook_path") if args.get(key)), None)
    if not isinstance(value, str):
        return None
    path = Path(value)
    return (path if path.is_absolute() else root / path).resolve()


def _within(path: Path, root: Path, scope: str, story: str | None) -> bool:
    resolved_root = root.resolve()
    try:
        relative = path.relative_to(resolved_root).as_posix()
    except ValueError:
        return False
    prefix = scope.replace("<STORY-ID>", story or "").rstrip("/")
    return relative == prefix or relative.startswith(prefix + "/")


def _approval_edit(args: dict) -> bool:
    values = [value for key, value in args.items() if key in {"content", "new_string", "patch", "text"} and isinstance(value, str)]
    return any(re.search(r"(?im)^\s*(?:status:\s*Approved|approved_by:|approved_on:)", value) for value in values)


def gate_problems(root: Path) -> list[str]:
    try:
        config = load_pipeline(root)
    except PipelineConfigError as exc:
        return [str(exc)]
    def git(*args: str) -> str | None:
        result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
        return result.stdout.strip() if result.returncode == 0 else None
    branch = git("branch", "--show-current")
    if branch is None:
        return ["not a Git checkout"]
    problems = []
    if not branch.startswith(config.get("branch_prefix", "sdlc/")):
        problems.append(f"branch '{branch}' is not {config.get('branch_prefix', 'sdlc/')}<STORY-ID>")
    story = branch.removeprefix(config.get("branch_prefix", "sdlc/"))
    config_rel = ".github/sdlc-pipeline.json"
    if git("ls-files", "--error-unmatch", config_rel) is None:
        problems.append("Copilot pipeline config is not committed")
    elif git("status", "--porcelain", "--", config_rel):
        problems.append("Copilot pipeline config has uncommitted changes")
    base = config.get("base_branch", "main")
    if git("rev-parse", "--verify", base) is None:
        problems.append(f"base branch '{base}' does not exist")
    else:
        diff = subprocess.run(
            ["git", "-C", str(root), "diff", "--quiet", f"{base}...HEAD", "--", config_rel],
            capture_output=True,
        )
        if diff.returncode != 0:
            problems.append("Copilot pipeline config differs from the base branch")
    for phase in config["phases"]:
        if not phase.get("required_before_remote"):
            continue
        rel = document_path(config, story, phase)
        path = root / rel
        if not path.is_file():
            problems.append(f"{rel} does not exist")
            continue
        status = front_matter(path.read_text(encoding="utf-8", errors="replace")).get("status", "")
        if status.lower() != "approved":
            problems.append(f"{rel} has status '{status or 'missing'}', not Approved")
        if git("status", "--porcelain", "--", rel):
            problems.append(f"{rel} has uncommitted changes")
    return problems


def commit_problem(root: Path, markers: list[tuple[Path, dict]], config: dict) -> str | None:
    if len(markers) != 1:
        return "an orchestrator phase commit requires exactly one active phase"
    marker = markers[0][1]
    story = marker.get("story")
    phase = next((item for item in config["phases"] if item.get("id") == marker.get("phase")), None)
    if not story or not phase:
        return "an orchestrator phase commit requires an active story and configured phase"
    document = document_path(config, story, phase)
    path = root / document
    status = front_matter(path.read_text(encoding="utf-8", errors="replace")).get("status", "") if path.is_file() else ""
    if status.lower() != "approved":
        return f"{document} must be Approved before it can be committed"
    result = subprocess.run(
        ["git", "-C", str(root), "diff", "--cached", "--name-only"], capture_output=True, text=True
    )
    if result.returncode != 0:
        return "could not inspect staged files for the phase commit"
    staged = {line.strip().replace("\\", "/") for line in result.stdout.splitlines() if line.strip()}
    if document not in staged:
        return f"phase commit must include its approved document: {document}"
    allowed_scopes = list(phase.get("write_scope", [])) + [reports_dir(config, story) + "/"]
    outside = [
        item for item in sorted(staged)
        if not any(item == scope.replace("<STORY-ID>", story).rstrip("/")
                   or item.startswith(scope.replace("<STORY-ID>", story).rstrip("/") + "/")
                   for scope in allowed_scopes)
    ]
    return f"phase commit includes files outside its scope: {', '.join(outside)}" if outside else None


def guard(payload: dict, root: Path) -> str | None:
    tool, args = _tool(payload)
    agent = _agent(payload)
    try:
        config = load_pipeline(root)
    except PipelineConfigError as exc:
        return str(exc)
    markers = _markers(root, str(payload.get("session_id", payload.get("sessionId", ""))))
    story = _story_for(args, markers)
    phase = _phase_for(agent, config)
    command = args.get("command", "")
    if isinstance(command, str):
        git_commands = set(git_subcommands(command))
        remote = remote_action(command)
        if remote:
            if agent != "sdlc-orchestrator":
                return f"{agent} may not run remote action '{remote}'; the orchestrator requires human approval"
            problems = gate_problems(root)
            if problems:
                return "SDLC remote action blocked: " + "; ".join(problems)
        if phase and git_commands & MUTATING_GIT:
            return f"{agent} may not change Git state; only the approved orchestrator gate may commit"
        if agent == "sdlc-orchestrator" and "commit" in git_commands:
            reason = commit_problem(root, markers, config)
            if reason:
                return reason
    if not phase:
        return None
    if _approval_edit(args):
        return f"{agent} may not record approval metadata"
    if tool in {"Write", "Edit", "NotebookEdit"}:
        path = _write_path(args, root)
        if path is None:
            return f"{agent} write is missing a verifiable file path"
        scopes = phase.get("write_scope", [])
        if not any(_within(path, root, scope, story) for scope in scopes):
            rel = path.relative_to(root.resolve()).as_posix() if path.is_relative_to(root.resolve()) else str(path)
            return f"{agent} may not write outside its configured scope: {rel}"
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("event", choices=("pre", "post"))
    parser.add_argument("--root", type=Path, default=REPO)
    args = parser.parse_args(argv)
    try:
        payload = json.load(sys.stdin)
        if not isinstance(payload, dict):
            raise ValueError("hook input must be a JSON object")
    except (ValueError, json.JSONDecodeError) as exc:
        if args.event == "pre":
            print(json.dumps({"permissionDecision": "deny", "permissionDecisionReason": str(exc)}))
        else:
            print("{}")
        return 0
    if args.event == "pre":
        reason = guard(payload, args.root)
        if reason:
            try:
                _append(args.root, payload, "copilot_hook: " + reason)
            except OSError:
                pass
            print(json.dumps({"permissionDecision": "deny", "permissionDecisionReason": reason}))
        else:
            print("{}")
    else:
        try:
            _append(args.root, payload)
        except (OSError, ValueError):
            pass
        print("{}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())