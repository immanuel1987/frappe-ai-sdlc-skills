#!/usr/bin/env python3
"""List what a Frappe app contains, with locations. Reads source only; standard library only.

  inventory.py ~/frappe-bench/apps/my_app
"""
import ast
import json
import re
import sys
from pathlib import Path


def main():
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir():
        sys.exit(__doc__)
    root = Path(sys.argv[1])
    doctypes, found = [], {k: [] for k in (
        "Whitelisted methods", "Guest methods", "Permission bypass", "Raw SQL", "Explicit commit",
        "Background jobs", "Outgoing HTTP", "Hooks", "Override or extension", "Tests")}

    def add(kind, path, line, text):
        found[kind].append(f"{path.relative_to(root)}:{line}  {text}")

    for f in sorted(root.rglob("*.json")):
        if "node_modules" in f.parts or f.parent.parent.name != "doctype" or f.stem != f.parent.name:
            continue
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except ValueError as e:
            print(f"cannot parse {f}: {e}")
            continue
        kind = [k for k in ("istable", "issingle", "is_submittable", "is_tree", "is_virtual") if d.get(k)]
        roles = sorted({p.get("role", "?") for p in d.get("permissions", [])})
        doctypes.append(f"{d.get('name')}  [{', '.join(kind) or 'normal'}]  fields={len(d.get('fields', []))}  "
                        f"roles={', '.join(roles) or 'none'}  {f.relative_to(root)}")
    for f in sorted(root.rglob("*.py")):
        if "node_modules" in f.parts:
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        try:
            tree = ast.parse(text)
        except SyntaxError as e:
            print(f"cannot parse {f}: {e}")
            continue
        for n in ast.walk(tree):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for d in n.decorator_list:
                    s = ast.unparse(d)
                    if "whitelist" in s:
                        guest = "allow_guest=True" in s
                        add("Guest methods" if guest else "Whitelisted methods", f, n.lineno, f"{n.name}  @{s}")
                if f.name.startswith("test_") and n.name.startswith("test"):
                    add("Tests", f, n.lineno, n.name)
            elif isinstance(n, ast.Call):
                name = ast.unparse(n.func)
                kw = {k.arg: ast.unparse(k.value) for k in n.keywords if k.arg}
                if kw.get("ignore_permissions") in ("True", "1"):
                    add("Permission bypass", f, n.lineno, f"{name}(ignore_permissions)")
                elif name in ("frappe.get_all", "frappe.db.get_all", "frappe.set_user"):
                    add("Permission bypass", f, n.lineno, name)
                if name in ("frappe.db.sql", "frappe.db.multisql", "frappe.db.sql_ddl"):
                    built = bool(n.args) and not isinstance(n.args[0], ast.Constant)
                    add("Raw SQL", f, n.lineno, name + ("  << query text is built at runtime, check for injection" if built else ""))
                elif name.endswith("db.commit"):
                    add("Explicit commit", f, n.lineno, name)
                elif name in ("frappe.enqueue", "frappe.enqueue_doc"):
                    add("Background jobs", f, n.lineno, name)
                elif re.match(r"(requests\.|.*make_(get|post|put|patch|delete)_request$)", name):
                    add("Outgoing HTTP", f, n.lineno, name)
            elif isinstance(n, ast.Assign) and "ignore_permissions" in ast.unparse(n.targets[0]):
                add("Permission bypass", f, n.lineno, ast.unparse(n))
        if f.name == "hooks.py":
            for n in tree.body:
                if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name):
                    key = n.targets[0].id
                    kind = "Override or extension" if key.startswith(("override_", "extend_doctype")) else "Hooks"
                    add(kind, f, n.lineno, key)
    print(f"== DocTypes ({len(doctypes)})")
    print("\n".join("  " + x for x in doctypes))
    for kind, rows in found.items():
        print(f"== {kind} ({len(rows)})")
        print("\n".join("  " + x for x in rows))
    for name in ("patches.txt",):
        for f in root.rglob(name):
            rows = [x.strip() for x in f.read_text(encoding="utf-8").splitlines() if x.strip() and x.strip()[0] != "#"]
            print(f"== {f.relative_to(root)} ({len(rows)})")
            print("\n".join("  " + x for x in rows))
    extra = [p.relative_to(root) for d in ("fixtures", "custom") for p in root.rglob(f"{d}/*.json") if "node_modules" not in p.parts]
    print(f"== Fixtures and exported customizations ({len(extra)})")
    print("\n".join(f"  {p}" for p in sorted(extra)))
    print("\nNot covered: Custom Fields, Client Scripts, Server Scripts and permissions that exist only on a site.")


if __name__ == "__main__":
    main()
