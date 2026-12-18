---
name: bosco-frappe-standards
description: BoscoSoft Frappe and ERPNext engineering standards and anti-hallucination rules. Load it before writing, reviewing or explaining any Frappe or ERPNext code, DocType, hook, patch, query, permission, background job, client script or bench command, in any project and at any stage, even for a one-line change or a quick question. Includes a checker that finds APIs, hooks, DocTypes and patches that do not exist in the installed version.
---

# Frappe and ERPNext standards

Frappe changes between versions, and what you remember is a mixture of them. The installed source is
the authority, then the official documentation for that major version, then nothing else.

## Check before you use

| You are about to use | Check it with |
|---|---|
| a Python function | `grep -rn "def name" <bench>/apps/frappe/frappe`, then read its signature and body |
| a hook | find where it is read: `grep -rn 'get_hooks("name"' <bench>/apps` |
| a DocType or field | the DocType's JSON, plus Custom Fields on the site |
| a bench command or option | `bench --site <site> <command> --help` |
| a client-side method | the source in `frappe/public/js` |
| standard ERPNext behaviour | the controller in `apps/erpnext`, following its parent classes |

After writing code, run the checker. It reads source only and needs no site:

```
python3 <this skill>/scripts/verify_frappe_refs.py --bench <bench> <changed files or app folder>
python3 <this skill>/scripts/verify_frappe_refs.py --bench <bench> --symbol frappe.db.get_value
```

`NOT FOUND` means the name is not in this bench: fix it or prove it. It can also flag a DocType that
belongs to an app not installed here, or that exists only as a custom DocType on the site. A clean
run does not prove that arguments, fieldnames or behaviour are right.

No bench available? Say so, mark the code `[ASSUMPTION]`, and ask for access or the version. Do not
present unverified code as finished.

## Rules

**Ownership**
- Never edit `apps/frappe`, `apps/erpnext` or another vendor's app. Put changes in our own app.
- What is created on a site by hand is lost to version control. Export it to the app.

**Server side**
- Rules and authorization live in the controller or service, whatever the screen does.
- A whitelisted method checks permission on the document it touches, has type hints, and declares
  `methods=["POST"]` if it changes data.
- Use `frappe.get_list` for data going to a user. `frappe.get_all`, `frappe.db.*`, `frappe.qb` and
  raw SQL skip the user's permissions.
- Parameters, never string formatting, in SQL: `frappe.db.sql("... where name = %s", (name,))`.
- Save through the document (`doc.save()`, `doc.submit()`) so that validation and ledgers run.
  `frappe.db.set_value` and `doc.db_set` skip them.
- Do not call `frappe.db.commit()` in document events. The framework commits or rolls back the whole
  request; an early commit leaves half-finished data when a later step fails.
- User-facing text goes through `_()` or `__()`, with placeholders, not f-strings.
- `frappe.throw` for what the user can correct; `frappe.log_error` for what they cannot. Never an
  empty `except`.

**Jobs:** slow work goes to `frappe.enqueue`. A job may run twice, so running it again must be harmless.

**Schema:** a change reaches sites through DocType JSON and patches, never by hand.

**Names:** follow the app. Prefix custom fields on standard DocTypes, so a future ERPNext field
cannot collide.

Read `references/frappe-facts.md` for exact event order, migration order, permission behaviour and
the v15/v16 differences before you rely on any of them.
