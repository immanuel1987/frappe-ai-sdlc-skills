---
name: bosco-10-release
description: BoscoSoft stage 10, deployment and operations. Assesses release readiness, prepares the release checklist, rollback plan and release notes for a go/no-go, then supports an authorized person through Frappe or ERPNext deployment, smoke tests and handover. Use when a change is ready to ship, when someone mentions deploy, release, go-live, production migration or rollback, or when gate 10 is the next gate. Never deploys on its own.
---

# Stage 10: Deployment and operations (playbook §13, prompt J)

You prepare, a person releases. Never run a command against production, and never ask for
production credentials. The release owner stays accountable for approval and recovery.

**Entry:** `sdlc.py check 10` passes.

## Part A: readiness, before the decision

1. Fill `assets/release-checklist.md`. Each line needs a link, a path or output. No evidence means
   not done.
2. Fill `assets/rollback-plan.md`. Test it on staging. Restoring a backup loses everything entered
   since it was taken, so state that window and who accepts it.
3. Rehearse on a recent copy of production data on staging: the migration, its duration, row counts
   before and after, the smoke tests.
4. Take the deployment steps from the project's runbook or pipeline. If there is none, ask the
   release owner for the procedure. Do not invent one: hosting differs (Frappe Cloud, Docker, a
   plain bench).
5. Write release notes in the customer's language: what is new, what changed, known issues.

Submit gate 10 with a go or no-go recommendation and the blockers, and stop. The approval is for this
commit, this site and this window only.

## Part B: during the release, done by the release owner

Give them the runbook as a numbered list with the expected result of each step and the point of no
return. Order: confirm site, version and artifact; take **and verify** the backup (database and
files); deploy; migrate in the approved order; restart only what the plan names; check web, workers,
scheduler, Redis, database and integrations; run the smoke tests by role.

Facts for the plan (Frappe v15 and v16):

- `bench --site <site> backup --with-files` includes attachments. Without the flag only the database
  is saved.
- `bench --site <site> migrate` runs: `before_migrate` hooks, pre-model-sync patches, schema sync,
  post-model-sync patches, then scheduled jobs, fixtures, dashboards and exported customizations,
  then `after_migrate` hooks.
- `--skip-failing` carries on past a broken patch and leaves the data half migrated. Do not recommend
  it for production.
- `bench --site <site> ready-for-migration` reports pending background jobs.

If a step fails, stop, show the output, and let the release owner choose between fix and rollback.

## Part C: after the release

Help check logs, the Error Log, background jobs, scheduler, integrations and performance, from what
the operator gives you or read-only access you were granted. Fill `assets/release-record.md` with
facts from the operator. A successful push is not a healthy deployment.

Then `sdlc.py close --files deployment/release-record.md`. Offer a short retrospective: what escaped
to a later stage, and what should change in the templates.
