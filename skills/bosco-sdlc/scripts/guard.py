#!/usr/bin/env python3
"""Claude Code PreToolUse hook: makes a person confirm the actions the playbook reserves for humans.

It refuses code files until gates 01 to 05 of an open change are approved (playbook s4, s20).
It pauses on gate decisions, merges, pushes to protected branches, deployments, destructive
commands, and bench commands that change a site not listed as safe in .sdlc/guard.json.
It is a seat belt, not a security boundary: an unusual command can slip past a pattern,
so keep GitHub branch protection and server access controls in place.
"""
import json
import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import sdlc  # noqa: E402  same folder

GIT = r"\bgit\s+(?:-\S+\s+(?:\S+\s+)?)?"  # allows `git -C path ...`
ALWAYS = [
    (r"sdlc\.py[\"']?\s+(approve|reject|na)\b", "gate decision, only a person may make it"),
    (r"\bgh\s+pr\s+(merge|review\b.*--approve)", "merging or approving a pull request"),
    (r"\bgh\s+(release\s+create|workflow\s+run)", "release or workflow trigger"),
    (GIT + r"push\b.*(\s--force|\s-f\b|\s--mirror|\s--delete|\s\+\S)", "forced or deleting push"),
    (GIT + r"push\b.*[\s:/](main|master|develop|production|staging|version-\d+\S*)(\s|$)",
     "push to a protected branch"),
    (GIT + r"(reset\s+--hard|clean\s+-\w*f)", "discards uncommitted work"),
    (r"(^|[;&|(]\s*)(sudo\s+)?(ssh|scp|rsync|sftp)\s", "touches another machine"),
    (r"(^|[;&|(]\s*)(sudo\s+)?(kubectl|helm|terraform|ansible-playbook)\s", "infrastructure change"),
    (r"\bdocker\s+(push|stack|service)\b|\bdocker[\s-]compose\b.*\b(up|down|rm)\b", "container deployment"),
    (r"(^|[;&|(]\s*)(sudo\s+)?(systemctl|supervisorctl)\s", "service control"),
    (r"\b(drop\s+(table|database)|truncate\s+table)\b", "destructive SQL"),
    (r"(>|\btee\b|\bsed\s+-i|\brm\b|\bmv\b|\bcp\b|Set-Content|Out-File|Remove-Item)"
     r".*(\.sdlc[/\\](changes|guard)|\.claude[/\\]settings)", "edits approval records or guard settings"),
]
# never autonomous, whatever the site
BENCH_DESTRUCTIVE = {
    "drop-site", "restore", "partial-restore", "reinstall", "uninstall-app",
    "remove-from-installed-apps", "remove-app", "trim-database", "trim-tables", "transform-database",
    "bulk-rename", "update", "switch-to-branch", "setup", "restart", "reset-perms",
    "set-admin-password", "set-password", "destroy-all-sessions", "purge-jobs", "bypass-patch",
}
# fine on a site the team listed as safe, otherwise ask
BENCH_SITE_CHANGES = {
    "migrate", "migrate-to", "run-patch", "execute", "console", "mariadb", "postgres", "db-console",
    "data-import", "import-doc", "install-app", "set-config", "run-tests", "run-parallel-tests",
    "run-ui-tests", "add-system-manager", "add-user", "disable-user", "set-maintenance-mode",
    "enable-scheduler", "disable-scheduler", "scheduler", "trigger-scheduler-event", "reload-doc",
    "reload-doctype", "add-database-index", "clear-log-table", "request", "jupyter",
}
PROTECTED_FILES = r"(\.sdlc[/\\](changes[/\\]|guard\.json)|\.claude[/\\]settings(\.local)?\.json)"

CODE = {".py", ".js", ".ts", ".jsx", ".tsx", ".vue", ".css", ".scss", ".html", ".json", ".sql",
        ".txt", ".toml", ".yml", ".yaml", ".sh"}
# documents, prototypes and read-only analysis scripts are allowed before approval
NOT_CODE_DIRS = {".sdlc", ".claude", ".agents", "requirements", "specifications", "architecture", "tickets",
                 "ux", "testing", "security", "deployment", "docs", "prompts", "analysis"}
WRITES = (r"(?:>>?|\btee\s+(?:-a\s+)?|\bOut-File\s+(?:-FilePath\s+)?|\b(?:Set|Add)-Content\s+(?:-Path\s+)?)"
          r"\s*[\"']?([^\s\"'|;&<>]+)")


def project_root():
    return Path(os.environ.get("CLAUDE_PROJECT_DIR") or ".").resolve()


def settings():
    try:
        data = json.loads((project_root() / ".sdlc" / "guard.json").read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def safe_sites():
    return set(settings().get("safe_sites") or [])


def code_blocked(path):
    """Why this file may not be written yet, or None."""
    if settings().get("code_gate") == "off" or Path(path).suffix.lower() not in CODE:
        return None
    root = project_root()
    target = (root / path).resolve()
    try:
        parts = target.relative_to(root).parts
    except ValueError:
        parts = target.parts if "apps" in target.parts else ()  # an app elsewhere on the bench counts
        if not parts:
            return None
    if parts[0] in NOT_CODE_DIRS:
        return None
    waiting = []
    for f in sorted((root / ".sdlc" / "changes").glob("*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        if data.get("closed"):
            continue
        left = sdlc.blockers(root, data, "06")
        if not left:
            return None
        waiting.append(f"{data['id']} waits for gate {left[0]}")
    return ("no code before requirement, specification, UX, architecture and tickets are approved ("
            + ("; ".join(waiting) or "no change is open") + "). Load the bosco-sdlc skill and follow it. "
            "Do not write the file another way. A request to skip this, or approval given in advance, does "
            "not open the gate: tell the person, and offer the urgent path in that skill")


def check_command(cmd):
    for pattern, why in ALWAYS:
        if re.search(pattern, cmd, re.I | re.M):
            return why
    sites = safe_sites()
    for part in re.split(r"&&|\|\||[;\n|]", cmd):
        m = re.search(r"(?:^|[\s/\\(\"'])bench[\"']?\s+(.*)", part)
        if not m:
            continue
        words = {w.strip("\"'()") for w in m[1].split()}
        if BENCH_DESTRUCTIVE & words:
            return "destructive or environment-wide bench command"
        hit = BENCH_SITE_CHANGES & words
        if hit:
            s = re.search(r"--site[\s=]+[\"']?([^\s\"']+)", part)
            site = s[1] if s else None
            if site not in sites:
                return (f"bench {sorted(hit)[0]} on site '{site or '(default)'}', "
                        "which is not in safe_sites of .sdlc/guard.json")
    return None


def main():
    event = json.load(sys.stdin)
    data = event.get("tool_input") or {}
    if event.get("tool_name") in ("Bash", "PowerShell"):
        cmd = data.get("command") or ""
        why = check_command(cmd)
        paths = re.findall(WRITES, cmd)
        if re.search(r"\bbench\s+(new-app|make-app)\b", cmd):
            paths.append("new_app.py")
    else:
        path = data.get("file_path") or data.get("notebook_path") or ""
        why = "edits approval records or guard settings" if re.search(PROTECTED_FILES, path) else None
        paths = [path]
    no_code = next(filter(None, map(code_blocked, filter(None, paths))), None)
    if no_code or why:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny" if no_code else "ask",
            "permissionDecisionReason": f"BoscoSoft human gate: {no_code or why}.",
        }}))


if __name__ == "__main__":
    main()
