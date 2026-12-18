# Architecture review: {{title}}

<!-- Tags, in square brackets: CONFIRMED name date | VERIFIED path:line or command | ASSUMPTION | OPEN -->

Change: {{ID}} | Specification: {{path}} | Commit inspected: {{hash}} | Versions: {{exact}}

## Current state
| Observation | Evidence |
|---|---|
| {{fact}} | {{path:line or command}} |

Not inspected: {{what, and why}}

## Options
| Option | Fits requirements | Cost and upkeep | Upgrade risk | Verdict |
|---|---|---|---|---|
| {{standard feature}} | {{yes, no, partly}} | {{note}} | {{note}} | {{chosen or rejected, why}} |

## Proposed design
{{components and how they work together; which app owns each}}

## Blast radius
| Affected | How | How found |
|---|---|---|
| {{DocType, API, role, report, job, integration}} | {{effect}} | {{search or path}} |

## Schema changes and migrations needing approval
| Change | Existing rows affected | Patch section | Reversible? |
|---|---|---|---|
| {{change, or "none"}} | {{count and how counted}} | {{pre or post model sync}} | {{yes, no, how}} |

## Permissions and security
{{who gains or loses access; new exposed methods; is a full security review mandatory (s20)?}}

## Performance
{{expected volume, queries, jobs; what must be measured}}

## Deployment and rollback
{{order, downtime, compatibility, how to go back}}

## Risks
| Risk | Likelihood | Impact | Response | Owner |
|---|---|---|---|---|
| {{risk}} | {{L/M/H}} | {{L/M/H}} | {{action}} | {{name}} |

## Decisions
{{ADR list}}
