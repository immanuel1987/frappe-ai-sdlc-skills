# Project context: {{project name}}

<!-- The fact base for every stage. Fill it by running commands and reading files, and write the
command or path next to each fact. Unknown = [OPEN], never a typical value. No passwords or keys. -->

Last verified: {{date}} by {{who}}

## People who decide

| Decision | Name |
|---|---|
| Requirements, specification, UX, UAT | {{product owner}} |
| Architecture, tickets, schema changes | {{technical lead}} |
| Code review (not the author) | {{reviewer}} |
| Security findings | {{security owner}} |
| Go/no-go and production release | {{release owner}} |

## Versions and apps

<!-- `bench version`, `bench --site <site> list-apps`, each app's __init__.py, python3 --version,
node --version, database version -->

| Item | Value | Verified by |
|---|---|---|
| Frappe | {{version}} | {{command or path}} |
| ERPNext | {{version or not installed}} | {{command or path}} |
| Other apps | {{name version}} | {{command or path}} |
| Python / Node | {{versions}} | {{command}} |
| Database | {{engine and version}} | {{command}} |

## Paths and sites

| Item | Value |
|---|---|
| Bench | {{path}} |
| Our app(s) | {{path, repository, default branch}} |
| Safe site for tests and migrate | {{site; also list it in .sdlc/guard.json}} |
| Staging site | {{site}} |
| Production site | {{site; agents never act on it}} |

## Commands that work here

| Purpose | Command |
|---|---|
| Run our tests | {{command}} |
| Lint and format | {{command}} |
| Build assets | {{command}} |
| CI workflow | {{path, mandatory checks}} |
| Deployment runbook | {{path or owner}} |

## Conventions and constraints

- Branch and commit convention: {{convention}}
- Where documents live: {{folders}}
- Existing customizations to respect: {{custom apps, custom fields, scripts}}
- Regulatory, contractual or data-sensitivity limits: {{limits}}
