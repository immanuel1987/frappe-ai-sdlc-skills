---
name: bosco-frappe-upgrade
description: Plan and rehearse Frappe and ERPNext version upgrades such as v14 to v15 or v15 to v16, including custom app compatibility, breaking changes, patches, print formats, rehearsal timing and rollback. Use when someone mentions upgrading, updating bench, a new major version, end of support or deprecated APIs in a Frappe project, and on the upgrade route of bosco-sdlc.
---

# Frappe and ERPNext upgrade

**Needs:** approved tickets (`sdlc.py check 06`), and `bosco-frappe-standards` loaded.

## Assess (stages 01 to 04)

1. Record the exact source and target versions and commits for every installed app, with Python, Node
   and database versions. Check in the target's `pyproject.toml` and `package.json` what it needs.
2. **One major version at a time.** v14 to v16 means v14, v15, v16, with checks in between.
3. Does every other app (HRMS, payments, regional, marketplace) have a release for the target? One
   missing app stops the whole upgrade.
4. Was standard code edited on the server? `git status` and `git log origin/<branch>..HEAD` in each
   app. These edits are lost in an upgrade: move them into our app first.
5. Read the official guide for each step and list what applies to **this** site:
   - Frappe: https://github.com/frappe/frappe/wiki (Migrating to version N)
   - ERPNext: https://github.com/frappe/erpnext/wiki (Migration Guide To ERPNext Version N)
   For v16, start with `references/v15-to-v16.md`.
6. Check our apps against the target source. Put the target's apps and ours in one folder `apps/`, then
   run `verify_frappe_refs.py --bench <folder> <our app>`. It finds removed functions, hooks and
   DocTypes. It does not find changed behaviour: compare those by reading.
7. List what exists only on the site: Custom Fields, Client and Server Scripts, print formats, reports,
   workspaces, Custom DocPerms.

## Rehearse

On a copy of production, on its own server or bench, with e-mail, scheduler and integrations off:

1. Back up with files, restore, and record counts and totals: trial balance, stock value, open documents.
2. Upgrade with the commands documented for this bench version (`bench --help`). Record each command,
   its output and duration.
3. If a patch fails, find the cause in the data or the code. Do not use `--skip-failing` or
   `bypass-patch` to get past it: the data stays half converted. A person may approve an exception.
4. Compare the same counts and totals. A difference blocks until it is explained.
5. Run our tests, the main journeys for each role, each print format and scheduled job, and integrations
   against their sandboxes.
6. Repeat from a fresh copy until it runs with no improvised step. The last run gives the downtime.

## Production

Gates 08 to 10 apply as usual, and the release owner runs the steps. After users enter data in the new
version there is no way back except the backup, so agree the latest time to decide. Afterwards watch the
Error Log, jobs and the first day's real transactions.
