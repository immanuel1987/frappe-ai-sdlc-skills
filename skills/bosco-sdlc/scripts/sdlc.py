#!/usr/bin/env python3
"""Gate tracker for the BoscoSoft AI-SDLC. Standard library only.

One JSON file per change in .sdlc/changes/, so parallel changes do not conflict in git.
A gate is approved against the exact content of the submitted files: edit a file
afterwards and the gate turns STALE and has to be approved again.

  sdlc.py start ADM-1 --title "Admission app" --route new-app
  sdlc.py status [--change ADM-1]
  sdlc.py submit 01 --files requirements/requirement-clarification.md
  sdlc.py submit 01 02 04 05 --files requirements/change-note.md     (small fixes)
  sdlc.py approve 01 --by "Name" --note "their words"                (human decision)
  sdlc.py reject 01 --by "Name" --note "what to change"
  sdlc.py na 03 --by "Name" --note "no UI change"
  sdlc.py check 06        exit 0 only when every earlier gate is open
  sdlc.py close --files deployment/release-record.md
"""
import argparse
import datetime
import hashlib
import json
import re
import sys
from pathlib import Path

STAGES = {
    "01": "Requirement discovery",
    "02": "Specification",
    "03": "UI/UX validation",
    "04": "Architecture review",
    "05": "Task breakdown",
    "06": "Development",
    "07": "Code review",
    "08": "Testing and QA",
    "09": "Security review",
    "10": "Deployment (go/no-go)",
}
GATES = [s for s in STAGES if s != "06"]  # 06 is evidenced by gate 07
ROUTES = ["new-app", "customization", "integration", "data-migration", "upgrade", "bugfix"]
NO_OPEN_ITEMS = {"01", "02", "05"}  # playbook s4: no coding while material items are unresolved


def die(msg):
    sys.exit(f"ERROR: {msg}")


def find_root():
    here = Path.cwd().resolve()
    for p in [here, *here.parents]:
        if (p / ".sdlc").is_dir():
            return p
    return here


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def digest(path):
    # normalise line endings so a git checkout on Windows does not look like an edit
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def visible_text(path):
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return ""  # screenshots and other binaries
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def load(root, change):
    folder = root / ".sdlc" / "changes"
    files = sorted(folder.glob("*.json")) if folder.is_dir() else []
    if change:
        path = folder / f"{change}.json"
        if not path.is_file():
            die(f"no change '{change}'. Known: {', '.join(f.stem for f in files) or 'none'}")
        return path, json.loads(path.read_text(encoding="utf-8"))
    live = []
    for f in files:
        data = json.loads(f.read_text(encoding="utf-8"))
        if not data.get("closed"):
            live.append((f, data))
    if not live:
        die("no open change. Run: sdlc.py start <ID> --title ... --route ...")
    if len(live) > 1:
        die("several open changes, pass --change: " + ", ".join(f.stem for f, _ in live))
    return live[0]


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def gate_state(root, data, gate):
    g = data["gates"].get(gate)
    if not g:
        return "PENDING"
    if g["state"] in ("SUBMITTED", "APPROVED"):
        for name, sha in g["files"].items():
            f = root / name
            if not f.is_file() or digest(f) != sha:
                return "STALE"
    return g["state"]


def is_open(root, data, gate):
    return gate_state(root, data, gate) in ("APPROVED", "N/A")


def blockers(root, data, stage):
    return [g for g in GATES if g < stage and not is_open(root, data, g)]


def record(data, gates, action, by="", note=""):
    data["history"].append({"at": now(), "action": action, "gates": gates, "by": by, "note": note})


def cmd_start(root, a):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", a.id):
        die("change id may use letters, digits, dot, dash and underscore only")
    path = root / ".sdlc" / "changes" / f"{a.id}.json"
    if path.exists():
        die(f"{a.id} already exists")
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"id": a.id, "title": a.title, "route": a.route, "started": now(),
            "closed": None, "gates": {}, "history": []}
    save(path, data)
    print(f"Started {a.id} ({a.route}). Next: stage 01.")


def cmd_status(root, a):
    _, data = load(root, a.change)
    print(f"{data['id']}: {data['title']}  [route: {data['route']}]")
    for s, name in STAGES.items():
        if s == "06":
            print(f"  06  {'-':<10} {name} (evidence is judged at gate 07)")
            continue
        g = data["gates"].get(s, {})
        who = f"  by {g['by']} {g['at'][:10]}" if g.get("by") else ""
        print(f"  {s}  {gate_state(root, data, s):<10} {name}{who}")
    if data["closed"]:
        print(f"CLOSED {data['closed']}")
        return
    todo = [g for g in GATES if not is_open(root, data, g)]
    if not todo:
        print("NEXT: authorised release by the release owner, then `close` with the release record.")
        return
    g = todo[0]
    state = gate_state(root, data, g)
    hint = {
        "SUBMITTED": "waiting for a human decision - STOP and ask",
        "STALE": "files changed after submission - show the human what changed and resubmit",
        "REJECTED": f"rework, then resubmit. Reason: {data['gates'].get(g, {}).get('note', '')}",
        "PENDING": "do the stage 06 tickets, then stage 07" if g == "07" else "work this stage",
    }[state]
    print(f"NEXT: {g} {STAGES[g]} - {hint}")


def cmd_submit(root, a):
    path, data = load(root, a.change)
    first = min(a.gates)
    missing = [g for g in blockers(root, data, max(a.gates)) if g not in a.gates]
    ask_03 = missing == ["03"] and len(a.gates) > 1  # small change: settle 03 in the same human answer
    if missing and not ask_03:
        die(f"cannot submit {first}: earlier gates not approved: {', '.join(missing)}")
    files = {}
    for name in a.files:
        f = (root / name).resolve()
        if not f.is_file():
            die(f"file not found: {name}")
        try:
            rel = f.relative_to(root).as_posix()
        except ValueError:
            die(f"{name} is outside the project")
        left = re.findall(r"\{\{[^}]*\}\}", visible_text(f))
        if left:
            die(f"{rel} still has unfilled template fields: {', '.join(sorted(set(left))[:5])}")
        files[rel] = digest(f)
    for g in a.gates:
        data["gates"][g] = {"state": "SUBMITTED", "files": files, "at": now()}
    record(data, a.gates, "submit", note=a.note)
    save(path, data)
    print(f"Submitted {', '.join(a.gates)}. STOP: a human must now approve or reject.")
    if ask_03:
        print("Gate 03 is still open: ask in the same message whether it is not applicable, and record `na 03` first.")


def cmd_approve(root, a):
    path, data = load(root, a.change)
    for g in a.gates:
        state = gate_state(root, data, g)
        if state != "SUBMITTED":
            die(f"gate {g} is {state}, only a SUBMITTED gate can be approved")
        missing = [b for b in blockers(root, data, g) if b not in a.gates]
        if missing:
            die(f"gate {g}: earlier gates not approved: {', '.join(missing)}")
        if g in NO_OPEN_ITEMS:
            n = sum(visible_text(root / f).count("[OPEN]") for f in data["gates"][g]["files"])
            if n and not a.accept_open:
                die(f"gate {g} has {n} [OPEN] item(s). Resolve them, or the approver states why they "
                    "are not material: --accept-open \"reason\"")
    for g in a.gates:
        data["gates"][g].update(state="APPROVED", by=a.by, at=now(), note=a.note)
        if a.accept_open:
            data["gates"][g]["open_items_accepted"] = a.accept_open
    record(data, a.gates, "approve", a.by, a.note)
    save(path, data)
    print(f"Approved {', '.join(a.gates)} by {a.by}.")


def cmd_reject(root, a):
    path, data = load(root, a.change)
    for g in a.gates:
        if g not in data["gates"]:
            die(f"gate {g} was never submitted")
    for g in a.gates:
        data["gates"][g].update(state="REJECTED", by=a.by, at=now(), note=a.note)
    record(data, a.gates, "reject", a.by, a.note)
    save(path, data)
    print(f"Rejected {', '.join(a.gates)}. Rework and resubmit.")


def cmd_na(root, a):
    path, data = load(root, a.change)
    if a.gates != ["03"]:
        die("only gate 03 (UI/UX) can be not applicable; scale the depth of the others instead")
    data["gates"]["03"] = {"state": "N/A", "files": {}, "by": a.by, "at": now(), "note": a.note}
    record(data, a.gates, "na", a.by, a.note)
    save(path, data)
    print("Gate 03 marked not applicable.")


def cmd_check(root, a):
    _, data = load(root, a.change)
    b = blockers(root, data, a.stage)
    if b:
        print(f"BLOCKED: stage {a.stage} needs: " +
              ", ".join(f"{g} ({gate_state(root, data, g)})" for g in b))
        sys.exit(1)
    print(f"OK: stage {a.stage} may proceed.")


def cmd_close(root, a):
    path, data = load(root, a.change)
    left = [g for g in GATES if not is_open(root, data, g)]
    if left:
        die(f"gates not approved: {', '.join(left)}")
    for name in a.files:
        if not (root / name).is_file():
            die(f"file not found: {name}")
    data["closed"] = now()
    data["release_record"] = a.files
    record(data, [], "close")
    save(path, data)
    print(f"Closed {data['id']}.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    def add(name, fn, gates=False, human=False, files=False):
        s = sub.add_parser(name)
        s.set_defaults(fn=fn)
        if name != "start":
            s.add_argument("--change")
        if gates:
            s.add_argument("gates", nargs="+", choices=GATES)
        if human:
            s.add_argument("--by", required=True, help="name of the person who decided")
            s.add_argument("--note", required=True, help="what they said")
        if files:
            s.add_argument("--files", nargs="+", required=True)
        return s

    s = add("start", cmd_start)
    s.add_argument("id")
    s.add_argument("--title", required=True)
    s.add_argument("--route", required=True, choices=ROUTES)
    add("status", cmd_status)
    add("submit", cmd_submit, gates=True, files=True).add_argument("--note", default="")
    add("approve", cmd_approve, gates=True, human=True).add_argument("--accept-open")
    add("reject", cmd_reject, gates=True, human=True)
    add("na", cmd_na, gates=True, human=True)
    add("check", cmd_check).add_argument("stage", choices=list(STAGES))
    add("close", cmd_close, files=True)
    a = p.parse_args()
    a.fn(find_root(), a)


if __name__ == "__main__":
    main()
