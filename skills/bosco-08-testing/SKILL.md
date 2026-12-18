---
name: bosco-08-testing
description: BoscoSoft stage 08, testing and QA. Derives scenarios from acceptance criteria, runs Frappe server tests, API checks and Playwright browser journeys, and produces an honest test report and UAT record. Use when a Frappe or ERPNext change needs a test plan, tests, regression, end-to-end or UAT preparation, or when gate 08 is the next gate.
---

# Stage 08: Testing and QA (playbook §11, prompt H)

Find out whether it works for the people who will use it, and say exactly what was not tested.

**Entry:** `sdlc.py check 08` passes. Record the commit you test: a later commit needs a new run.

## Plan

Fill `assets/test-plan.md` from the acceptance criteria. For each criterion cover the cases that
apply: normal, boundary, invalid, permission denied, failure of something outside. Add regression
for the blast radius from stage 04. Choose the cheapest level that proves the point: unit, then
integration, then API, then browser.

## Frappe server tests

- Run: `bench --site <safe-site> run-tests --app <app>`; narrow with `--doctype`, `--module` or
  `--test`. The site needs `allow_tests`. Tests write to it, so never use a shared site.
- Base class: v15 `frappe.tests.utils.FrappeTestCase`; v16 `IntegrationTestCase` or `UnitTestCase`
  from `frappe.tests` (the old class is deprecated there). Follow what the app already uses.
- Use pytest only if the project has adopted it.
- Test permissions as a real user, not as Administrator, who bypasses them: `with self.set_user(email):` in a
  test case, then try to read, write and list. Assert that access is refused.
- Create your own data. Do not depend on records that happen to be on the site.
- Submittable documents: test submit, cancel and amend. For stock or accounts, assert the ledger
  entries themselves, and that they balance after cancellation.

## Browser tests (Playwright, if the project uses it)

- Automate the journeys that matter, once per role.
- Prefer role and label selectors, with a stable test ID where needed. Wait for a visible state,
  never a fixed time.
- Keep traces, screenshots, console and network errors for failures.
- A flaky test is a defect to investigate. Do not hide it with retries.

## Report

Fill `assets/test-report.md`. Report Passed, Failed, Blocked and Not Run separately, each with
evidence. Never turn "I could not run it" into "passed". Each failure becomes a defect and goes back to
stage 06; then rerun it and the related regression tests.

## UAT

Give the business owner a script in their language with real examples, on staging. UAT results come
only from them: record name, date and words. An agent cannot perform UAT.

## Exit

Every criterion has a result, no critical or high defect is open, and UAT is recorded or scheduled by a
named person. Submit gate 08 with a recommendation and stop.
