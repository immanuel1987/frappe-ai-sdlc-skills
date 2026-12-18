---
name: bosco-frappe-app-development
description: Build a new Frappe app or add modules, DocTypes, controllers, hooks, scheduled jobs, whitelisted APIs, portal pages and fixtures to an existing custom app. Use for a new product or module on Frappe, when someone says create an app, DocType, workflow, web form or background job, and on the new-app route of bosco-sdlc.
---

# Frappe app development

**Needs:** approved tickets (`sdlc.py check 06`), and `bosco-frappe-standards` loaded.

## New app

1. Confirm that a new app is right: behaviour of its own, or customizations that must be versioned.
   Several small apps for one customer are harder to maintain than one.
2. Agree name, title, publisher, license and branch with a person: the name is painful to change.
3. `bench new-app <name>` asks these questions and creates `hooks.py`, `patches.txt` with both
   sections, pre-commit settings and, if chosen, a GitHub workflow. Keep that structure.
4. Put real dependencies in `required_apps` in `hooks.py` and version limits in `pyproject.toml`
   under `[tool.bench.frappe-dependencies]`.
5. Install on the safe site, run the empty test suite, commit. Now you have a baseline.

## DocTypes

Create them in developer mode, or write the JSON and migrate the safe site. Compare with a similar
DocType in the same version rather than writing the JSON from memory.

Decide each of these on purpose, from the specification:

- **Kind:** normal, child table, single, tree, submittable. Submittable means it can never simply be
  edited later: the user has to cancel and amend. Choose it for documents with consequences.
- **Naming:** by field, series or hash. Renaming later touches every link.
- **Links, not text,** for anything that exists as a record.
- **Permissions:** roles for each action; permission level 1 for sensitive fields.
- **Indexes:** `search_index` for fields used in filters on large tables.
- **Unique** rules in the database as well as in `validate`, because two requests can pass
  `validate` at the same moment.

## Where code goes

| Need | Place |
|---|---|
| Rule on our DocType | its controller: `validate`, `before_submit`, `on_submit`, `on_cancel` |
| Rule on another app's DocType | `doc_events` in `hooks.py`; see `bosco-erpnext-customization` |
| Logic used in several places | a plain module function that the controllers call |
| Called from the browser or outside | whitelisted method, thin, calling that function |
| Periodic work | `scheduler_events`; long work uses the `_long` events |
| Slow work from a request | `frappe.enqueue` |
| Default records for every site | filtered `fixtures`; site-specific setup goes in `after_install` |
| Change to existing data | patch |

Whatever `on_submit` creates, `on_cancel` must reverse. Write both in the same ticket, with a test.

```python
import frappe
from frappe import _


@frappe.whitelist(methods=["POST"])
def approve_admission(name: str) -> str:
    doc = frappe.get_doc("Admission", name)   # example DocType of our own app
    doc.check_permission("write")
    doc.approve()                             # the rule lives in the controller
    return doc.status
```

## Screens

- Form: `frappe.ui.form.on` in the DocType's JS. It guides the user; the server decides.
- Lists, workspaces and web forms first, a custom page or Vue app only if stage 03 approved it.
- Portal pages: a visitor is untrusted. Filter by the logged-in user on the server.

## Scheduled and background jobs

Log start, result and failure; process in batches; continue after one bad record, and report it. Make
a second run harmless. Name the job with `job_id` when duplicates matter.

## Patches

`bench create-patch` writes one interactively. Default to `[post_model_sync]`; use
`[pre_model_sync]` only to read an old column before it changes. Test on a copy of realistic data,
twice, and print the row counts. A patch on a shared site is an approved migration.

## Done when

- a fresh site can install the app, and an existing site can migrate to it
- tests cover the rules, denied access, submit and cancel
- `verify_frappe_refs.py` is clean, or each remaining line is explained
- nothing that the feature needs exists only on your site
