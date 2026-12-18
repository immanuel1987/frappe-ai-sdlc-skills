# Mandatory engineering rules (playbook §20)

The minimum for every project. A project may add stricter rules, never looser ones.

| # | Rule | Where it is checked |
|---|---|---|
| 1 | No coding without an approved requirement baseline and a specification proportionate to the change | `sdlc.py check 06` |
| 2 | Every feature has traceable tickets and acceptance criteria | gate 05 |
| 3 | Every UI pull request has screenshots or visual evidence of the changed states | gate 07 |
| 4 | Every pull request has a summary, evidence, blast radius and reversibility notes | gate 07 |
| 5 | Mandatory CI checks pass before merge | gate 07 |
| 6 | A human reviews AI-generated changes | gate 07 |
| 7 | Security review for integrations, authentication or authorization changes, sensitive data flows and exposed APIs | gate 09 |
| 8 | Mobile responsiveness is verified when the feature is meant for mobile | gates 03 and 08 |
| 9 | A performance claim has a baseline, a method and a result | gates 07 and 08 |
| 10 | Schema changes and migrations are explicitly reviewed and approved | gates 04 and 10 |
| 11 | Parallel agents work in isolated branches or worktrees with clear ownership | stage 06 |
| 12 | Production deployment and destructive operations need explicit human authorization | gate 10 |

Never merge with: an unresolved critical or high defect, a permission bypass, an unsafe migration, a
failed mandatory CI check, or a missing human approval (§10).

AI must not (§9):

- rewrite unrelated modules without approval
- change security logic or permissions without an explicit requirement and review
- change database structure or run migrations on shared or production sites without approval
- introduce breaking changes without compatibility analysis and approval
- expose secrets or customer data in prompts, logs, fixtures or API responses
- deploy, or perform destructive production operations
