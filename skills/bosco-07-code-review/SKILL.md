---
name: bosco-07-code-review
description: BoscoSoft stage 07, code review. Independently reviews a Frappe or ERPNext diff or pull request against the approved specification, reporting findings with severity and file:line plus summary, evidence, blast radius and reversibility, and prepares the PR description. Use when development is finished, when someone asks to review code, a branch or a PR, or when gate 07 is the next gate. Read-only.
---

# Stage 07: Code review (playbook §10, prompt G)

Judge the diff, not the description of it. An AI summary is not proof. Do not change files while
reviewing. If you wrote the code, use a fresh agent with read-only access where the tool allows it,
giving it the specification, the tickets and the diff, but not your opinion of them.

**Entry:** `sdlc.py check 07` passes and all tickets have evidence.

## Do

1. Get the real diff against the target branch, including JSON, patches and fixtures.
2. Read each changed file around the change, and the callers of what changed.
3. Rerun the tests and the linter yourself. Copy the output. Check that CI ran on this commit.
4. Compare with the tickets: what is missing, and what was added without being asked?
5. Work through the checklist. For each finding give severity, `file:line`, what goes wrong with
   which input, and the fix. If you cannot describe a concrete failure, it is a question, not a finding.

## Checklist

- acceptance criteria met; architecture and conventions followed
- permissions and validation enforced on the server
  - each `@frappe.whitelist` method checks that this user may do this to this document
  - each `ignore_permissions`, `frappe.get_all` and raw SQL that returns data to a user is justified
- no SQL built from input with f-strings, `%` or `.format`
- `frappe.db.set_value` and `db_set` not used where validations or ledgers depend on document events
- errors handled and logged without exposing data; no `frappe.db.commit()` inside document events
- queries in loops, missing indexes, unbounded lists
- patches safe on real data, safe to run again, in the right section; fixtures contain only our records
- tests cover normal, boundary, failure and denied access, and would fail if the code were wrong
- background jobs safe to retry
- screenshots for changed screens; user-facing text translatable
- no unrelated change, secret, debug output or unapproved dependency

## Exit

Fill `assets/review-report.md` and `assets/pull-request.md`. Severity: **Critical/High** (data loss,
wrong ledger, permission bypass, unsafe migration) and failed mandatory CI block the merge. Fixes go
back to stage 06 and are reviewed again.

Create the pull request only if a person has approved publishing the branch. Submit gate 07 and stop.
A human reviewer who is not the author approves. The merge itself is a person's action. Where §20
requires a security review, recommend merging only after gate 09.
