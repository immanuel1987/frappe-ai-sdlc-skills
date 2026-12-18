---
name: bosco-04-architecture
description: BoscoSoft stage 04, architecture review. Inspects the real Frappe bench and code, then assesses design, blast radius, data migration, permissions, performance and rollback before implementation, recording decisions as ADRs. Use after the specification is approved, when someone asks for an impact analysis, technical design review or assessment of an existing Frappe or ERPNext codebase, or when gate 04 is the next gate.
---

# Stage 04: Architecture review (playbook §7, prompt C)

Read-only: change no files except your report. A finding without a path or command output is an
opinion, so label it as one.

**Entry:** `sdlc.py check 04` passes. Load `bosco-frappe-standards`.

## Inspect

Run `python3 <this skill>/scripts/inventory.py <app folder>` for a first map of an app. It lists
DocTypes, hooks, whitelisted methods, permission bypasses, raw SQL, patches, fixtures and tests with
their locations. Then read the parts this change touches.

| Area | Questions |
|---|---|
| Versions | Exact Frappe, ERPNext and app versions; are they compatible with each other? |
| Boundaries | Which app should own this? What already exists that does it? |
| Data | DocTypes, child tables, links, naming, indexes, who owns each record |
| Backend | Controllers, `doc_events`, overrides, services, background jobs, API methods. Does another app already hook the same DocType? |
| Frontend | Client scripts, `doctype_js`, pages, portals, Vue code |
| On the site, not in code | Custom Fields, Property Setters, Client Scripts, Server Scripts, Workflows, Custom DocPerms. Ask for an export if you cannot see the site |
| Access | Role permissions, User Permissions, permission hooks, company separation |
| Integrations | Authentication, contract, timeout, retry, what happens on failure |
| Performance | Queries per request, loops that query, table size, caching, queues |
| Change over time | Patches, backward compatibility, deployment order, rollback |

## Decide

1. Compare at least two workable designs when the choice is material, and include "use standard".
2. List the blast radius: every module, DocType, API, role, report, print format, job and
   integration that reads or writes what changes, and how you searched for them.
3. State whether the change can be undone, and what cannot be (dropped data, posted ledgers).
4. Write an ADR (`assets/adr.md`) for each decision that would be costly to reverse.
5. A problem you find outside scope is recorded for the owner, not fixed here.

## Exit

Fill `assets/architecture-review.md`. Every schema change and migration is listed separately, since
each needs explicit approval. Submit gate 04 with the ADRs and stop. The technical lead approves.
