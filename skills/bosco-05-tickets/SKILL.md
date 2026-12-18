---
name: bosco-05-tickets
description: BoscoSoft stage 05, task breakdown. Converts an approved specification into small, traceable, independently testable Frappe or ERPNext tickets with acceptance criteria, dependencies and a safe parallel plan. Use after gates 02 to 04 are approved, when someone asks to split work into tasks, stories, an epic or GitHub issues, or when gate 05 is the next gate.
---

# Stage 05: Task breakdown (playbook §8, prompt E)

A ticket is a piece of behaviour someone can verify, not a list of files to edit.

**Entry:** `sdlc.py check 05` passes.

## Do

1. Slice by behaviour, through all layers where possible. "Applicant can submit an admission and sees
   the rejection reason" is a good slice; "write admission.js" is not.
2. Put shared foundations first: DocTypes, roles, the API contract. Others depend on them.
3. Write each ticket from `assets/ticket.md` as `tickets/<ID>.md`, or as a GitHub issue if the team
   works there and a person agreed to publish. Use the project's prefix, for example `ADM-001`.
4. Give every ticket the expected files. Mark tickets that share a DocType JSON, `hooks.py`,
   `patches.txt`, fixtures or an API contract: they must run in order or have one owner.
5. Write `tickets/README.md`: the list, the dependency graph, the order, what can run in parallel.
6. Check coverage: every acceptance criterion belongs to at least one ticket, and no ticket contains
   behaviour the specification does not.

If a ticket needs more than one sentence of "and", split it. Tests belong in the ticket that adds the
behaviour; a separate ticket is only for regression or end-to-end suites.

## Exit

- every ticket has all the fields of the template, with no `[OPEN]` in scope or criteria
- the graph has no cycles and the first ticket can start today
- schema changes, migrations and security-relevant tickets are labelled

Submit gate 05 and stop. Approval covers these tickets only; a new ticket later needs approval too.
