# Frappe facts, checked in source

Read from Frappe v15.131.0 and v16.66.0, and ERPNext v15.129.3 and v16.64.0, on 17 December 2026.
Both lines are still changing: if your version differs, read the file named here in your bench.

## Document events (`frappe/model/document.py`)

| Action | Order |
|---|---|
| Insert | `before_insert`, `before_validate`, `validate`, `before_save`, *row written*, `after_insert`, `on_update`, `on_change` |
| Save | `before_validate`, `validate`, `before_save`, *written*, `on_update`, `on_change` |
| Submit | `before_validate`, `validate`, `before_submit`, *written*, `on_update`, `on_submit`, `on_change` |
| Cancel | `before_cancel`, *written*, `on_cancel`, `on_change` |
| Update after submit | `before_update_after_submit`, *written*, `on_update_after_submit`, `on_change` |
| Delete | `on_trash`, `on_change`, *deleted*, `after_delete` |
| Rename | `before_rename`, `after_rename` |
| Discard a draft (v16) | `before_discard`, `on_discard` |

`validate` does not run on cancel. `before_save` does not run on submit.

## Migration order (`frappe/migrate.py`)

1. `before_migrate` hooks
2. patches in `[pre_model_sync]`
3. DocType schema sync
4. patches in `[post_model_sync]`
5. scheduled jobs, fixtures, dashboards, then exported customizations
6. `after_migrate` hooks

A post-model-sync patch therefore runs **before** new fixtures and exported Custom Fields exist. A
patch that fills a new Custom Field must create it first with `create_custom_fields`
(`frappe.custom.doctype.custom_field.custom_field`), or the work belongs in `after_migrate`.

## Patches (`frappe/modules/patch_handler.py`)

- If `patches.txt` has any section it needs both, or migrate fails. A file with no sections is
  treated as all pre-model-sync.
- Each patch runs once per site, recorded in Patch Log by its **whole line**. Changing the line, even
  a comment at its end, makes it run again.
- Each patch has its own transaction: committed at the end, rolled back on an error.
- `bench migrate --skip-failing` records a failing patch as skipped and goes on. List patches that
  must never be skipped in the `never_skip_patches` hook.
- `rename_field` (`frappe.model.utils.rename_field`) expects the new field to exist already, so it
  belongs after the sync.

## Fixtures (`frappe/utils/fixtures.py`)

- Every migrate imports them again and overwrites edits made on the site.
- `fixtures = ["Custom Field"]` exports every app's custom fields. Always filter to your own records.

## Permissions

- `frappe.get_list` applies them. `frappe.get_all` sets `ignore_permissions=True` and removes the row limit.
- Administrator passes every check, so tests run as Administrator prove nothing about access.
- `permission_query_conditions` restricts lists. `has_permission` decides for one document. They are
  separate: implement both, with the same rule.
- The `has_permission` hook can only take access away, never grant it.

## Requests (`frappe/app.py`, `frappe/__init__.py`)

- POST, PUT, PATCH and DELETE commit at the end. GET rolls back, so a write in a GET call vanishes.
- `@frappe.whitelist()` without `methods` accepts GET as well as POST.
- Type hints on whitelisted methods are validated during requests.
- Order for rate limits: `@frappe.whitelist(...)` on top, `@rate_limit(...)` from
  `frappe.rate_limiter` below it.

## Background jobs (`frappe/utils/background_jobs.py`)

- `frappe.enqueue(method, queue="default", timeout=None, job_id=None, deduplicate=False, enqueue_after_commit=False, **kwargs)`.
- `deduplicate=True` needs a `job_id` and only prevents a second copy while one is queued or running.
- Use `enqueue_after_commit=True` when the job reads what this request is saving, or it may start first.
- `scheduler_events` changes take effect after `bench migrate`.

## Reports (`frappe/desk/query_report.py`)

- A report run from Desk needs the role on the report and "report" permission on its reference DocType.
- Rows are then filtered by User Permissions using Link columns in the result. If the column is
  missing, or the report only returns totals, nothing is filtered: the query must restrict it.

## Configuration

- Server Scripts run only if `server_script_enabled` is set in `common_site_config.json`.
- Creating or changing standard DocTypes needs `developer_mode`.

## v15 and v16 compared

| Topic | v15 | v16 |
|---|---|---|
| Runtime | Python >=3.11, Node >=18 | Python >=3.14, Node >=24 |
| `has_permission` hook returning None | allows | **denies**; return True to allow |
| Changing a standard controller | `override_doctype_class` (one app wins) | also `extend_doctype_class`, a mixin that several apps can use |
| `override_doctype_class` | subclassing advised | must be a subclass, or it fails |
| Default list order | `modified desc` | `creation desc`; add `order_by` where logic depends on it |
| `get_all` / `get_list` engine | `db_query` | query builder; recheck SQL functions in `fields` |
| `frappe.db.get_value` on a Single | text | typed values |
| `frappe.db.commit()` in a document hook | works, but breaks atomicity | ignored, with a warning |
| Test base class | `frappe.tests.utils.FrappeTestCase` | `IntegrationTestCase`, `UnitTestCase` from `frappe.tests` |
| In a test? | `frappe.flags.in_test` | `frappe.in_test` |
| `make_get_request` and similar | **no timeout argument** | accept `timeout` |
| Desk address | `/app` | `/desk` |
| Print formats | classic and beta | classic ones print, but no new ones; removed in v17 |
| Accounts frozen until | Accounts Settings | Company |

The v16 behaviour comes from the source and from the official guide:
https://github.com/frappe/frappe/wiki/Migrating-to-version-16 (dated 10 October 2026).

Documentation: https://docs.frappe.io/framework and https://docs.frappe.io/erpnext
