#!/usr/bin/env python3
"""Find invented Frappe/ERPNext references by checking code against the installed source.

Reads source only: imports nothing, needs no running site. Standard library only.

  verify_frappe_refs.py --bench ~/frappe-bench ~/frappe-bench/apps/my_app    (files or folders)
  verify_frappe_refs.py --bench ~/frappe-bench --symbol frappe.db.get_value

Checks: dotted frappe.*/app.* references and imports, methods on frappe.db, dotted paths and
hook names in hooks.py, patches.txt entries, and DocType names passed as literals.
NOT FOUND means "not in this bench": fix it or prove it exists. A clean result does not prove
that arguments, fieldnames or behaviour are right; read the source for those.
"""
import argparse
import ast
import functools
import json
import re
import sys
from pathlib import Path

# runtime proxies: what hangs off these cannot be known from source
DYNAMIC = {"local", "flags", "session", "form_dict", "conf", "response", "request", "cache", "qb", "lang",
           "user", "message_log", "error_log", "debug_log", "client_cache", "job", "site", "monitor"}
DOCTYPE_CALLS = {"get_doc", "new_doc", "get_list", "get_all", "get_value", "set_value", "exists", "count",
                 "get_cached_doc", "get_cached_value", "get_single", "get_single_value", "get_meta",
                 "delete_doc", "has_permission", "get_last_doc", "set_single_value"}


class Source:
    def __init__(self, bench):
        apps = bench / "apps"
        if not apps.is_dir():
            sys.exit(f"ERROR: {apps} not found. Pass the bench folder with --bench.")
        self.apps = {d.name: d / d.name for d in apps.iterdir() if (d / d.name / "__init__.py").is_file()}
        if "frappe" not in self.apps:
            sys.exit(f"ERROR: no frappe app in {apps}")

    @functools.cached_property
    def doctypes(self):
        names = set()
        for root in self.apps.values():
            for f in root.rglob("doctype/*/*.json"):
                if f.stem == f.parent.name:
                    try:
                        data = json.loads(f.read_text(encoding="utf-8"))
                    except ValueError:
                        continue
                    if isinstance(data, dict) and data.get("doctype") == "DocType":
                        names.add(data["name"])
        return names

    @functools.cached_property
    def hook_names(self):
        """Hook names some installed app actually reads, plus those in Frappe's own app template."""
        names = set()
        for root in self.apps.values():
            for f in root.rglob("*.py"):
                text = self.read(f)
                names.update(re.findall(r"hooks\(\s*[\"'](\w+)[\"']", text))
                names.update(re.findall(r"hooks\.get\(\s*[\"'](\w+)[\"']", text))
                names.update(re.findall(r"hooks\.(\w+)", text))
        for app in ("frappe", "erpnext"):
            if app in self.apps:
                names.update(re.findall(r"^(\w+)\s*=", self.read(self.apps[app] / "hooks.py"), re.M))
        template = self.read(self.apps["frappe"] / "utils" / "boilerplate.py")
        names.update(re.findall(r"^#?\s?(\w+) = ", template, re.M))
        return names

    @staticmethod
    def read(path):
        return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""

    def module_file(self, parts):
        """Longest prefix of parts that is a module: (file, number of parts used)."""
        if parts[0] not in self.apps:
            return None, 0
        cur, used = self.apps[parts[0]], 1
        for p in parts[1:]:
            if (cur / p).is_dir():
                cur, used = cur / p, used + 1
            elif (cur / f"{p}.py").is_file():
                return cur / f"{p}.py", used + 1
            else:
                break
        return cur / "__init__.py", used

    @functools.lru_cache(maxsize=None)
    def names(self, path):
        """Top-level names of a module. A (module, name) value is an import to follow. None = unknown."""
        if not path.is_file():
            return {}
        try:
            tree = ast.parse(self.read(path))
        except SyntaxError:
            return None
        out = {}

        def visit(body):
            for n in body:
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    out[n.name] = n
                    if n.name == "__getattr__":
                        # lazily served names are spelled as strings somewhere in the module
                        out["*lazy*"] = {s.value for s in ast.walk(tree)
                                         if isinstance(s, ast.Constant) and isinstance(s.value, str)}
                elif isinstance(n, (ast.Assign, ast.AnnAssign)):
                    for t in getattr(n, "targets", None) or [n.target]:
                        out.update((x.id, n) for x in ast.walk(t) if isinstance(x, ast.Name))
                elif isinstance(n, ast.Import):
                    out.update(((a.asname or a.name).split(".")[0], n) for a in n.names)
                elif isinstance(n, ast.ImportFrom):
                    self._import_from(n, path, out)
                elif isinstance(n, (ast.If, ast.Try, ast.With)):
                    visit(n.body)
                    visit(getattr(n, "orelse", []))
                    for h in getattr(n, "handlers", []):
                        visit(h.body)

        visit(tree.body)
        return out

    def _import_from(self, n, path, out):
        mod = n.module or ""
        if n.level:
            app = next(r for r in self.apps.values() if path.is_relative_to(r))
            base = path.parent
            for _ in range(n.level - 1):
                base = base.parent
            mod = ".".join(x for x in [".".join(base.relative_to(app.parent).parts), mod] if x)
        for a in n.names:
            if a.name != "*":
                out[a.asname or a.name] = (mod, a.name)
                continue
            f, used = self.module_file(mod.split("."))
            if f and f != path and used == len(mod.split(".")):
                # a star import does not carry over a module's lazy __getattr__
                for k, v in (self.names(f) or {}).items():
                    if k != "*lazy*":
                        out.setdefault(k, v)
            else:
                out["*dynamic*"] = n

    @functools.cached_property
    def db_methods(self):
        found = set()
        for f in (self.apps["frappe"] / "database").rglob("*.py"):
            for n in ast.walk(ast.parse(self.read(f))):
                if isinstance(n, ast.ClassDef):
                    for b in n.body:
                        if isinstance(b, ast.FunctionDef):
                            found.add(b.name)
                        elif isinstance(b, (ast.Assign, ast.AnnAssign)):
                            for t in getattr(b, "targets", None) or [b.target]:
                                found.update(x.id for x in ast.walk(t) if isinstance(x, ast.Name))
                elif isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == "self" \
                        and isinstance(n.ctx, ast.Store):
                    found.add(n.attr)
        return found

    def resolve(self, dotted, depth=0):
        """None if it resolves or cannot be decided, else the part that is missing."""
        parts = dotted.split(".")
        if parts[:2] == ["frappe", "db"]:
            return None if len(parts) < 3 or parts[2] in self.db_methods else f"frappe.db.{parts[2]}"
        if parts[0] == "frappe" and len(parts) > 1 and parts[1] in DYNAMIC:
            return None
        f, used = self.module_file(parts)
        if not f or used == len(parts):
            return None
        names = self.names(f)
        if names is None or "*dynamic*" in names:
            return None
        node = names.get(parts[used])
        if parts[used] in names.get("*lazy*", ()) or re.fullmatch(r"__\w+__", parts[used]):
            return None
        if node is None:
            return ".".join(parts[:used + 1])
        if isinstance(node, tuple) and depth < 6 and node[0].split(".")[0] in self.apps:
            return dotted if self.resolve(".".join([*node, *parts[used + 1:]]), depth + 1) else None
        return None  # attributes of classes, instances and values are not checked


def dotted_name(node):
    out = []
    while isinstance(node, ast.Attribute):
        out.append(node.attr)
        node = node.value
    return ".".join([node.id, *reversed(out)]) if isinstance(node, ast.Name) else None


def check_python(src, path, report):
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (SyntaxError, UnicodeDecodeError) as e:
        report(path, getattr(e, "lineno", 1) or 1, "cannot parse", str(e))
        return
    inner = {id(n.value) for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    # try: import x / except ImportError is a deliberate version fallback
    guarded = {id(x) for n in ast.walk(tree) if isinstance(n, ast.Try)
               and any("ImportError" in ast.dump(h.type) or "ModuleNotFound" in ast.dump(h.type)
                       for h in n.handlers if h.type) for x in ast.walk(n)}
    bound = {a.asname or a.name.split(".")[0] for t in ast.walk(tree) if isinstance(t, ast.Import) for a in t.names}
    for n in ast.walk(tree):
        if id(n) in guarded:
            continue
        if isinstance(n, ast.Attribute) and id(n) not in inner:
            name = dotted_name(n) or ""
            root = name.split(".")[0]
            # a local variable may share an app's name, so only follow imported roots
            if root in src.apps and root in bound and (bad := src.resolve(name)):
                report(path, n.lineno, "symbol", bad)
        elif isinstance(n, ast.ImportFrom) and not n.level and n.module and n.module.split(".")[0] in src.apps:
            for a in n.names:
                if a.name != "*" and (bad := src.resolve(f"{n.module}.{a.name}")):
                    report(path, n.lineno, "import", bad)
        elif isinstance(n, ast.Call) and n.args:
            parts = (dotted_name(n.func) or "").split(".")
            first = n.args[0]
            if parts[0] == "frappe" and parts[-1] in DOCTYPE_CALLS and (len(parts) == 2 or parts[1:-1] == ["db"]) \
                    and isinstance(first, ast.Constant) and isinstance(first.value, str) \
                    and first.value and first.value not in src.doctypes:
                report(path, n.lineno, "DocType", first.value)
    if path.name == "hooks.py" and path.parent.name in src.apps:
        check_hooks(src, path, tree, report)


def check_hooks(src, path, tree, report):
    for n in tree.body:
        if not (isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)):
            continue
        key = n.targets[0].id
        if not key.startswith("_") and key not in src.hook_names:
            report(path, n.lineno, "hook name", key)
        for s in ast.walk(n.value):
            if isinstance(s, ast.Constant) and isinstance(s.value, str) \
                    and re.fullmatch(r"[a-z_]\w*(\.\w+){2,}", s.value) and s.value.split(".")[0] in src.apps \
                    and not s.value.endswith((".js", ".css", ".html", ".svg")):
                if bad := src.resolve(s.value):
                    report(path, s.lineno, "hook path", bad)


def check_patches(src, path, report):
    lines = path.read_text(encoding="utf-8").splitlines()
    sections = {x.strip() for x in lines if x.strip().startswith("[")}
    if sections and not {"[pre_model_sync]", "[post_model_sync]"} <= sections:
        report(path, 1, "patches.txt", "needs both [pre_model_sync] and [post_model_sync]")
    for i, line in enumerate(lines, 1):
        entry = line.split("#")[0].strip()
        if not entry or entry[0] == "[" or entry.startswith("execute:"):
            continue
        parts = entry.split()[0].split(".")
        f, used = src.module_file(parts)
        names = src.names(f) if f and used == len(parts) else {}
        if names is not None and "execute" not in names:
            report(path, i, "patch", entry)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bench", required=True, type=Path)
    ap.add_argument("--symbol", action="append", default=[], help="check one dotted name")
    ap.add_argument("paths", nargs="*", type=Path)
    a = ap.parse_args()
    if not a.symbol and not a.paths:
        ap.error("give --symbol or at least one path")
    src = Source(a.bench.expanduser())
    problems = 0

    def report(path, line, kind, what):
        nonlocal problems
        problems += 1
        print(f"{path}:{line}: NOT FOUND {kind}: {what}")

    for s in a.symbol:
        bad = s if s.split(".")[0] not in src.apps else src.resolve(s)
        problems += bool(bad)
        print(f"NOT FOUND symbol: {bad}" if bad else f"found, or runtime-only (read the source): {s}")
    count = 0
    for p in a.paths:
        if not p.exists():
            sys.exit(f"ERROR: {p} does not exist")
        for f in sorted(p.rglob("*")) if p.is_dir() else [p]:
            if "node_modules" in f.parts:
                continue
            if f.suffix == ".py":
                count += 1
                check_python(src, f, report)
            elif f.name == "patches.txt":
                count += 1
                check_patches(src, f, report)
    if a.paths:
        print(f"{count} file(s) checked, {problems} reference(s) not found.")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
