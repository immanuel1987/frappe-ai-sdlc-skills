---
name: bosco-frappe-performance
description: Measure and improve the speed of Frappe or ERPNext screens, APIs, reports, background jobs and database queries, including indexes, caching and queues, with a baseline and a result. Use when someone says ERPNext is slow, times out, locks or uses high CPU, when a feature must handle large volume, or when a performance claim needs evidence.
---

# Performance

§20: a performance claim needs a baseline, a method and a result. No number, no claim.

**Measuring is read-only. A change needs approved tickets** (`sdlc.py check 06`). Load
`bosco-frappe-standards`.

## 1. Baseline

Write down: which action, which user, how much data, how long now, how long is acceptable and who said
so. Measure several times with realistic volume: a fast query on 50 rows proves nothing about 5
million. Use a copy or the safe site. Measuring on production is the owner's decision.

## 2. Find where the time goes

| Tool | Shows |
|---|---|
| Recorder (Desk) | every query of a request, duplicates, time, call stack |
| `EXPLAIN` / `ANALYZE` | whether a query uses an index, rows examined |
| `bench --site <site> execute <method> --profile` | Python time by function |
| Browser network tab | server time against download and rendering |
| Slow query log, RQ Job, worker count | load on the system; ask the operator |

Change nothing until the largest part is known.

## 3. Usual causes, cheapest first

1. A query inside a loop: fetch once with `in`, then look up in a dict.
2. Fetching everything: list the fields, filter in the database, use pages.
3. `frappe.get_doc` only to read one field: `frappe.db.get_value`, or `frappe.get_cached_value` for
   masters that rarely change.
4. Missing index for a frequent filter. Check with `EXPLAIN` before and after. Define it in the app,
   through `search_index` on the field or `frappe.db.add_index` in `on_doctype_update` or a patch, so
   that every site has it. Each index slows writing and takes space. Adding one to a large production
   table can block it: plan it as a migration.
5. Slow work in the request: move it to a job.
6. Heavy code in a `"*"` entry of `doc_events`, or in `validate` of a busy DocType.
7. Caching: last, because stale data is a new defect. State what clears it. Never cache one user's
   permitted data under a key that another user shares.

Workers, memory and database settings belong to the operator: recommend with evidence.

## 4. Prove it

Same action, data and method again. Report before, after, and the number of queries. Check that results
are identical and permissions still apply. Protect it with a query-count test
(`assertQueryCount` in Frappe's test case) where it matters.
