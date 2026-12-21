---
name: bosco-06-development
description: BoscoSoft stage 06, development. Implements approved Frappe or ERPNext tickets test-first on a branch, checks every API and field against the installed source, and collects evidence for review. Use when tickets are approved and code, DocTypes, patches, client scripts or tests must be written or changed, or when someone says implement, code or build this ticket.
---

# Stage 06: Development (playbook §9, prompt F)

Work through the approved tickets on your own, one at a time, in dependency order.

**Entry:** `sdlc.py check 06` must pass. If it does not, do not write code: go to the blocking gate.
Load `bosco-frappe-standards` and the route's skill. For Vue code, use the Vue companions in
`bosco-sdlc/references/skill-governance.md` if they are installed.

## Before the first edit

- `git status`: leave uncommitted work you did not make untouched, and ask about it.
- Work on a branch, never on a protected one.
- Read the code you will change, its callers, and one similar feature in the same app to copy its
  conventions. Say in a few lines what you will change and what could be affected.
- Run the existing tests for the area, so that you know what already failed.

## For each ticket

1. **Red.** Write a test for the behaviour at the agreed seam. Run it and see it fail for the right reason.
2. **Green.** Make the smallest change that passes.
3. **Refactor** with the tests passing.
4. Add tests for invalid input, boundaries and a user without permission. Check the server, not the screen.
5. Run `verify_frappe_refs.py` (in `bosco-frappe-standards`) on the files you changed, then the linter
   and the related tests.
6. Read your own diff. Remove anything the ticket did not ask for.
7. Commit in the repository's convention, with the ticket ID.
8. Record in `tickets/<ID>-record.md`: files changed, tests with their real output, risks, remaining
   work. Do not edit the approved ticket itself: its approval lapses when the file changes.

Where a test first is not practical (a print format, a workspace), say so and record how you checked it.

## Boundaries

- Business rules and authorization live on the server. Hiding a button is not access control.
- Never edit files inside `apps/frappe` or `apps/erpnext`.
- Migrate and run tests only on the safe site named in `project-context.md`. A test run writes to
  that site's database.
- No production data, keys or customer names in tests, fixtures, logs or prompts.
- If the ticket turns out to be wrong or too small, stop and ask. Do not widen it quietly.
- Two failed attempts at the same error: stop guessing, reproduce it in the
  smallest case, read the code path that fails, and report if the cause is still unclear.

## Exit

Every criterion of every ticket has a passing test or recorded evidence, the checker finds no
unexplained reference, and the branch holds only this change. Continue to `bosco-07-code-review`;
this stage has no gate of its own because gate 07 judges its evidence.
