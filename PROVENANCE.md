# Where each rule comes from

Source: `BoscoSoft_AI_SDLC_Playbook_v1.1.pdf`. Frappe facts: the source of Frappe v15.131.0 and v16.66.0
and ERPNext v15.129.3 and v16.64.0, and the official v16 migration guides, read on 17 December 2026.

## Playbook to skill

| Playbook section | Skill |
|---|---|
| §1 to 3 Overview, stack, lifecycle | bosco-sdlc |
| §4 Requirement discovery, prompt A | bosco-01-requirements |
| §5 Specification, prompt B | bosco-02-specification |
| §6 UI/UX validation, prompt D | bosco-03-ux-validation |
| §7 Architecture review, prompt C | bosco-04-architecture |
| §8 Task breakdown, prompt E | bosco-05-tickets |
| §9 Development, prompt F | bosco-06-development, bosco-frappe-standards |
| §10 Code review, prompt G | bosco-07-code-review |
| §11 Testing, prompt H | bosco-08-testing |
| §12 Security review, prompt I | bosco-09-security |
| §13 Deployment, prompt J | bosco-10-release |
| §14 CI/CD | bosco-frappe-ci |
| §15 Orchestration | bosco-sdlc, `references/orchestration.md` |
| §16 Documentation structure | bosco-sdlc, and the templates in each skill |
| §17 Prompt library | used in the matching stage skill |
| §18, 19 Skills catalogue and governance | bosco-sdlc, `references/skill-governance.md` |
| §20 Mandatory rules | bosco-sdlc, `references/mandatory-rules.md` |
| §21 Adoption | README |

## Added, not in the playbook

Please confirm these as team standard, or change them.

| Addition | Why |
|---|---|
| Skills for app development, customization, integration, data migration, upgrade, bug fixing, reports and print, performance | the playbook covers these types of work but has no procedure for them |
| Origin tags `[VERIFIED]`, `[CONFIRMED]`, `[ASSUMPTION]`, `[OPEN]` | makes "do not invent" checkable |
| `sdlc.py`, `guard.py`, `verify_frappe_refs.py`, `inventory.py` | enforce or check rules the playbook states in words |
| Who approves each gate | the playbook names the requester or product owner for requirements, a human reviewer, and the release owner; the other names are proposals |
| One combined approval for small changes, and what counts as small | §2 and §5 allow proportionate depth but set no limit |
| UI/UX is the only gate that can be "not applicable" | other stages are scaled, not skipped |
| Merge after gate 09 when §20 requires a security review | the playbook does not state when the merge happens |
| Accounting and stock rules, data reconciliation, cutover | engineering judgement for ERPNext, not playbook text |
| Frontend and Vue companions in `skill-governance.md` | requested by the team for Vue screens and UI review; the playbook names only frontend-design and web-design-guidelines for UI work |

## Points in the playbook to correct

1. The cover and document control say version 1.0; the footer and file name say 1.1.
2. `qa` is listed under mattpocock/skills, but that repository has no such skill (17 December 2026).
3. `grill-me`, `to-spec`, `to-tickets`, `implement`, `implement-spec`, `wayfinder` and
   `improve-codebase-architecture` can only be started by a person typing their name. An autonomous agent
   cannot use them, so the stage skills here are self-contained.
4. `prototype` is credited to mattpocock in the catalogue, but the install command uses emilkowalski. Both
   exist and they are different skills.
5. §6 lists `prototype` twice.
6. §18 and §7 to §12 name skills without a publisher. They are listed in `skill-governance.md` and none
   was assumed.

## Not covered

The playbook's scope also mentions native mobile apps and AI/RAG projects. The stages apply to them, but
there is no specialist skill for them here.
