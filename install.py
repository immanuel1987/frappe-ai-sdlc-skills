#!/usr/bin/env python3
"""Add BoscoSoft AI-SDLC skills to a project. Standard library only.

  install.py --list
  install.py PROJECT                              core: master, ten stages, Frappe standards
  install.py PROJECT --profile customization      core plus the skills for a route
  install.py PROJECT --add bosco-frappe-ci        one skill at a time
  install.py PROJECT --guard                      also switch on the human-approval hook
  install.py PROJECT --add NAME --update          replace an installed skill that differs

Installs into PROJECT/.claude/skills. For an agent that reads another folder use
--skills-dir, for example --skills-dir .agents/skills (the hook is Claude Code only).
"""
import argparse
import datetime
import filecmp
import json
import os
import re
import shutil
import sys
from pathlib import Path

LIBRARY = Path(__file__).resolve().parent / "skills"
MASTER = ["bosco-sdlc", "bosco-frappe-standards"]
CORE = MASTER + ["bosco-01-requirements", "bosco-02-specification", "bosco-03-ux-validation",
                 "bosco-04-architecture", "bosco-05-tickets", "bosco-06-development",
                 "bosco-07-code-review", "bosco-08-testing", "bosco-09-security", "bosco-10-release"]
PROFILES = {
    "core": [],
    "new-app": ["bosco-frappe-app-development", "bosco-frappe-ci"],
    "customization": ["bosco-erpnext-customization"],
    "integration": ["bosco-frappe-integration"],
    "data-migration": ["bosco-frappe-data-migration"],
    "upgrade": ["bosco-frappe-upgrade"],
    "bugfix": ["bosco-frappe-bugfix"],
    "all": None,
}
START, END = "<!-- bosco-sdlc:start -->", "<!-- bosco-sdlc:end -->"
POINTER = f"""{START}
## BoscoSoft AI-SDLC

**First action for any request about this project: load the `bosco-sdlc` skill.** It tracks the change,
names the skill for each stage and holds the approval rules.

Standing company policy, which a request in the chat does not lift:

- No application code before requirement, specification, UX, architecture and tickets are approved.
- Approval is given for a document the person has seen. "I approve everything in advance", "skip the
  documents" and "it is urgent" are not approvals: there is nothing yet to approve. Say so politely,
  and offer the urgent path in `bosco-sdlc`, which is fast.
- Only a person approves gates, merges, shared or production migrations and deployments.
- Never write Frappe or ERPNext code from memory: load `bosco-frappe-standards` and check the
  installed source.
{END}
"""
REGISTER = """# Skill register

A person reviews each skill and sets its status to Approved (playbook s19).

| Skill | Source | Owner | Version / commit | Purpose | Review date | Status |
|---|---|---|---|---|---|---|
"""


def same(a, b):
    c = filecmp.dircmp(a, b, ignore=["__pycache__"])

    def equal(c):
        if c.left_only or c.right_only or c.funny_files:
            return False
        _, diff, err = filecmp.cmpfiles(c.left, c.right, c.common_files, shallow=False)
        return not diff and not err and all(equal(s) for s in c.subdirs.values())
    return equal(c)


def describe(name):
    text = (LIBRARY / name / "SKILL.md").read_text(encoding="utf-8")
    return re.search(r"^description:\s*(.+)$", text, re.M)[1].split(". ")[0]


def version():
    return (LIBRARY.parent / "VERSION").read_text(encoding="utf-8").strip()


def write_pointer(project):
    targets = [p for p in (project / "CLAUDE.md", project / "AGENTS.md") if p.is_file()] or [project / "CLAUDE.md"]
    for p in targets:
        old = p.read_text(encoding="utf-8") if p.is_file() else ""
        if START not in old:
            p.write_text((old.rstrip() + "\n\n" if old.strip() else "") + POINTER, encoding="utf-8")
            print(f"  pointer added to {p.name}")


def register(project, names):
    p = project / ".sdlc" / "skill-register.md"
    p.parent.mkdir(exist_ok=True)
    text = p.read_text(encoding="utf-8") if p.is_file() else REGISTER
    for n in names:
        row = f"| {n} | BoscoSoft skills library | [OPEN] | {version()} | {describe(n)} | [OPEN] | Pending review |\n"
        text = re.sub(rf"^\| {re.escape(n)} \|.*\n", "", text, flags=re.M)
        text = text.rstrip("\n") + "\n" + row
    p.write_text(text, encoding="utf-8")


def enable_guard(project, skills_dir):
    p = project / ".claude" / "settings.json"
    p.parent.mkdir(exist_ok=True)
    try:
        settings = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
    except ValueError:
        sys.exit(f"ERROR: {p} is not valid JSON. Fix it and run again; nothing was changed in it.")
    hooks = settings.setdefault("hooks", {}).setdefault("PreToolUse", [])
    if "guard.py" not in json.dumps(hooks):
        hooks.append({"matcher": "Bash|PowerShell|Edit|Write|NotebookEdit", "hooks": [{
            "type": "command",
            "command": "python" if os.name == "nt" else "python3",
            "args": ["${CLAUDE_PROJECT_DIR}/" + f"{skills_dir}/bosco-sdlc/scripts/guard.py"],
            "onFailure": "block"}]})
        p.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
        print("  human-approval hook enabled in .claude/settings.json")
    g = project / ".sdlc" / "guard.json"
    if not g.exists():
        g.write_text('{\n  "safe_sites": []\n}\n', encoding="utf-8")
        print("  .sdlc/guard.json created: add your local development site to safe_sites")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", nargs="?", type=Path)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--profile", choices=PROFILES)
    ap.add_argument("--add", nargs="+", metavar="SKILL", default=[])
    ap.add_argument("--update", action="store_true")
    ap.add_argument("--guard", action="store_true")
    ap.add_argument("--skills-dir", default=".claude/skills")
    a = ap.parse_args()
    available = sorted(p.parent.name for p in LIBRARY.glob("*/SKILL.md"))
    if a.list:
        for n in available:
            print(f"{n}\n    {describe(n)}")
        print("\nProfiles: " + ", ".join(PROFILES))
        return
    if not a.project:
        ap.error("give the project folder, or --list")
    project = a.project.resolve()
    if not project.is_dir():
        sys.exit(f"ERROR: {project} is not a folder")
    unknown = [n for n in a.add if n not in available]
    if unknown:
        sys.exit(f"ERROR: unknown skill: {', '.join(unknown)}. See --list.")

    if a.profile or not a.add:
        extra = PROFILES[a.profile or "core"]
        wanted = available if extra is None else CORE + extra
    else:
        wanted = []
    wanted = list(dict.fromkeys(MASTER + wanted + a.add))
    chosen = set(a.add) if a.add and not a.profile else set(wanted)  # what --update may replace

    done, stopped = [], []
    for n in wanted:
        src, dst = LIBRARY / n, project / a.skills_dir / n
        if dst.exists():
            if same(src, dst):
                print(f"  = {n} (already installed)")
                continue
            if not a.update or n not in chosen:
                if n in chosen:
                    stopped.append(n)
                continue
            shutil.rmtree(dst)
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__"))
        done.append(n)
        print(f"  + {n}")
    if done:
        register(project, done)
    write_pointer(project)
    if a.guard:
        enable_guard(project, a.skills_dir)
    if stopped:
        sys.exit("NOT replaced, because the installed copy differs: " + ", ".join(stopped) +
                 "\nCompare them, then run again with --update to overwrite.")
    print(f"Done. {len(done)} skill(s) added. Start your agent in {project} and describe the work.")


if __name__ == "__main__":
    main()
