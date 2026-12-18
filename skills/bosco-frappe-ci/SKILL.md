---
name: bosco-frappe-ci
description: Set up or repair GitHub Actions CI, linting, pre-commit, dependency and secret scanning, branch protection and pull request rules for a Frappe or ERPNext app repository. Use when a repository has no CI, when checks fail or are flaky, when someone asks about a pipeline, branch protection or commit convention, and on the new-app route of bosco-sdlc.
---

# CI and GitHub standard (playbook §14)

**Needs:** approved tickets (`sdlc.py check 06`).

## Start from what exists

1. Read `.github/workflows`, `.pre-commit-config.yaml`, `pyproject.toml`. Improve these rather than adding
   a second system beside them.
2. No CI? Use Frappe's own template for the installed version. It is in
   `apps/frappe/frappe/utils/boilerplate.py` (`github_workflow_template`,
   `linter_workflow_template`, `precommit_template`), and `bench new-app` writes it if you choose the
   GitHub workflow. It contains the matching Python, Node and database versions and the correct
   bench commands.
3. Adapt it: our branch names; `bench get-app` for each app in `required_apps`, with the **same major
   version** as production.

Known differences between the templates: v15 uses Python 3.11, Node 18 and MariaDB 10.6; v16 uses
Python 3.14, Node 24 and MariaDB 11.8.

## Baseline

| Check | Practice |
|---|---|
| Format and lint | Ruff for Python; the repository's JS/Vue tools. Do not run two linters for the same rules |
| Server tests | `bench --site test_site run-tests --app <app>` |
| Browser tests | critical Playwright journeys, where configured |
| Reference checker | `verify_frappe_refs.py --bench ~/frappe-bench` on our app: needs no site, runs in minutes |
| Dependencies and secrets | the team's approved scanners |
| Commits and PRs | conventional types (`feat`, `fix`, `refactor`, `test`, `docs`, `chore`) if adopted |
| PR template | Summary, Evidence, Blast radius, Reversibility (`pull-request.md` in `bosco-07-code-review`) |

## Security of the pipeline

- Give workflows the least permission: `permissions: contents: read`.
- Secrets live in GitHub, never in YAML, and are not available to pull requests from forks.
- Pin third-party actions to a commit. Never put a PR title or branch name straight into a `run:` line.
- Deployment is a separate workflow behind a GitHub environment with required reviewers: the human
  gate, enforced by GitHub.

## Branch protection

Prepare the exact settings and let a repository administrator apply them: require a pull request, one
approval or more from someone other than the author, the mandatory checks, no force push, no bypass.
An agent does not change repository settings.

## Done when

CI passes on a real pull request, a deliberate failing test turns it red, and merging is blocked while it
is red. Never make it green by skipping tests, lowering rules or adding retries without a person's
agreement and a ticket to undo it.
