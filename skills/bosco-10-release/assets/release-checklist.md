# Release checklist: {{version}} for {{site}}

Change: {{ID}} | Commit or tag: {{hash}} | Release owner: {{name}} | Window: {{date, time, zone}}

| # | Check | Status | Evidence |
|---|---|---|---|
| 1 | Pull request approved by a human, reviews complete | {{done, not done}} | {{link}} |
| 2 | CI and required tests pass on this commit | {{status}} | {{link}} |
| 3 | UAT accepted by the business owner | {{status}} | {{path, name}} |
| 4 | Security findings resolved or formally accepted | {{status}} | {{path}} |
| 5 | Patch order reviewed, migration rehearsed on a copy | {{status}} | {{duration, row counts}} |
| 6 | Versions compatible: Frappe, ERPNext, our apps, Python, Node | {{status}} | {{path}} |
| 7 | Backup and rollback plan confirmed and tested | {{status}} | {{path}} |
| 8 | Dependencies, configuration and secrets ready (names only) | {{status}} | {{list}} |
| 9 | Release notes written, affected modules named | {{status}} | {{path}} |
| 10 | Users informed, support ready | {{status}} | {{who}} |
| 11 | Smoke tests and monitoring defined | {{status}} | {{list}} |

## Smoke tests
| Role | Action | Expected |
|---|---|---|
| {{role}} | {{action}} | {{result}} |

## Blockers and risks
{{list or none}}

## Recommendation
{{GO or NO-GO}}, because {{reason}}. Decision: the release owner.
