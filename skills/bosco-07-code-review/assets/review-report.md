# Code review: {{ID}}

Commit range: {{base..head}} | Reviewer: {{agent or name}} | Date: {{date}}

## Summary
{{what changed and why}}

## Evidence
| Check | Command | Result |
|---|---|---|
| Tests | {{command}} | {{passed, failed, not run; output or path}} |
| Lint | {{command}} | {{result}} |
| Reference checker | {{command}} | {{result}} |
| CI on this commit | {{link}} | {{result}} |

## Findings
| # | Severity | File:line | What goes wrong, with which input | Fix | Status |
|---|---|---|---|---|---|
| 1 | {{Critical, High, Medium, Low}} | {{path:line}} | {{failure}} | {{fix}} | {{open or fixed in commit}} |

## Specification coverage
| AC | Met? | Evidence |
|---|---|---|
| {{AC-01}} | {{yes, no, partly}} | {{test or file}} |

Added without being requested: {{list or none}}

## Blast radius
{{modules, DocTypes, APIs, roles, reports, integrations and existing data that may be affected}}

## Reversibility
{{how to roll back; what the migration makes irreversible}}

## Not reviewed
{{what and why, or "nothing"}}

## Recommendation
{{ready for human approval, or changes needed}}. The decision belongs to the human reviewer.
