---
name: bosco-frappe-bugfix
description: Diagnose and fix defects and support tickets in Frappe or ERPNext, from reproduction and root cause to regression test and data repair. Use when someone reports an error, traceback, wrong total, missing record, permission problem, stuck background job, failed migrate or "it worked yesterday", and on the bugfix route of bosco-sdlc.
---

# Bug fixing and maintenance

Find the cause before changing anything. A fix for a guessed cause hides the real one and adds another.

Finding the cause is stage 01 to 04 work, so it needs no approval: it is read-only. The fix is code, so it
needs the approved change note first (`bosco-sdlc/assets/change-note.md`).

## 1. Get the facts

Exact message and full traceback (Error Log), user and role, document, steps, time, since when, how
often, how many affected. What changed: deployment, migrate, setting, data, version? Mask customer data
in whatever you are sent.

**Is it urgent?** If money, stock or access is wrong now, tell the owner at once and suggest a way to
limit the damage (disable the job, pause the integration). A person decides and does it.

## 2. Reproduce

On the safe site, with the same version and role. Before approval, keep reproduction scripts in
`analysis/`; they become the failing test later. If it cannot be
reproduced, say so, and ask for what is missing. Do not "fix" it blind.

## 3. Find the cause

- Read the traceback from the bottom to the first line in our code, then read that code.
- Make one hypothesis, predict what you would see if it were true, then look. Write down what you ruled out.
- `git log -p` and `git bisect` when it used to work.

| Symptom | Look at |
|---|---|
| Works as Administrator only | role permissions, User Permissions, permission hooks (v16 needs True) |
| Change not visible | cache, build, migrate not run, worker not restarted, a Property Setter on the site |
| Saved value disappears | a later hook, a client script, a write in a GET request, `fetch_from` |
| Rule not applied | code path uses `db_set` or `db.set_value`; import or patch flags |
| Only on one site | Custom Fields, Client or Server Scripts, other apps, different commit |
| Job never runs or runs twice | scheduler enabled, workers running, RQ Job and Scheduled Job Log, idempotency |
| Wrong stock or accounts | back-dated entries, reposting status, cancelled documents, custom ledger code |
| Is it ours at all? | the same steps on a clean site without our app; search ERPNext's issues |

## 4. Fix

1. Change note with cause, evidence and regression criteria. Approval.
2. Failing test first, then the smallest fix at the cause, not at the symptom.
3. Search for the same mistake elsewhere and report it. Fix it only if it is in the approved scope.
4. A fault in ERPNext itself: check whether a later release fixes it. Prefer updating, or reporting it
   upstream, to copying code.

## 5. Repair the data

The fix stops new damage; the records already wrong remain. Count them, list them, and propose the
repair separately. It follows `bosco-erpnext-customization` for ledgers, with a dry run, a backup and
approval.

## Done when

The test fails without the fix and passes with it, related tests pass, the reporter confirms, damaged
data is repaired or accepted by name, and the cause is written down for the next person. Gates 07 to 10
apply, at a depth that fits. An emergency changes how fast people answer, not who decides.
