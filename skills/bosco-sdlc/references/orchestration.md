# Running several agents (playbook §15)

One coordinating agent, plus specialists with bounded work. The coordinator keeps the approved
specification, the ticket graph, the integration branch and the final status. Use specialists
when tickets are independent or when a review should not be done by the author. One agent working
in order is fine for everything else.

| Role | Skill | Writes? |
|---|---|---|
| Business analyst | `bosco-01-requirements`, `bosco-02-specification` | documents |
| Architect | `bosco-04-architecture` | documents |
| UI/UX designer | `bosco-03-ux-validation` | prototypes, documents |
| Planner | `bosco-05-tickets` | tickets |
| Developer | `bosco-06-development` and the route skill | code on its own branch |
| Code reviewer | `bosco-07-code-review` | no, read-only |
| QA engineer | `bosco-08-testing` | tests, reports |
| Security reviewer | `bosco-09-security` | no, read-only |
| Release owner | a person; `bosco-10-release` prepares the evidence | |

## Brief for an implementation agent

It knows only what you send. Include:

- the ticket file and the approved specification (paths, not retyped)
- `.sdlc/project-context.md` and the skills to load
- the branch or worktree it owns, and the files it may change
- the expected evidence: tests by name, command output, screenshots
- "Stop and report if you need anything outside this scope. Do not merge, migrate a shared site,
  deploy or record approvals."

## Parallel work

- One branch or Git worktree per ticket, with one named owner.
- Agree DocTypes, API contracts and shared interfaces first, and merge them first.
- Never run in parallel tickets that touch the same file, the same DocType JSON, `hooks.py`,
  `patches.txt`, or fixtures. These files are shared by almost every Frappe ticket, so let one
  ticket own them, or run those tickets in order.
- Two agents should not use the same test site at the same time: tests write to its database.
- Read each agent's diff and rerun its tests before integrating. Its summary is not evidence.

Subagents never approve gates. Only the coordinator records a decision, after a person makes it.

## MCP

MCP connects tools; it does not authorise anything. If Frappe is exposed through MCP, it still
needs authentication, a least-privilege user, server-side permission checks, a limited tool list
and audit logs. Use a non-production site for agent access.
