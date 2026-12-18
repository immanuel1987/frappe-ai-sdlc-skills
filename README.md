# BoscoSoft AI-SDLC skills

The BoscoSoft AI-SDLC Playbook v1.1 as installable agent skills for Frappe and ERPNext projects. The
agent works on its own inside each stage and stops at every gate until a person decides.

## Start a project

Needs Python 3.9 or newer. On Windows type `python` where this page says `python3`.

```
python3 install.py /path/to/project --profile new-app --guard
```

Profiles: `core`, `new-app`, `customization`, `integration`, `data-migration`, `upgrade`, `bugfix`,
`all`. Every profile includes the core: the master, the ten stages and the Frappe standards.

Then open the project in T3 Code or Claude Code and describe the work in your own words, for example
"We need an admission app for a school". The master skill takes it from there.

## Add skills one by one

When a ticket needs something more, the master skill names the skill and waits for you to add it:

```
python3 install.py --list
python3 install.py /path/to/project --add bosco-frappe-integration
```

An installed skill that your team has edited is never overwritten unless you add `--update`.

## The skills

| Skill | Use |
|---|---|
| **bosco-sdlc** | **Master: route, stages, gates, which skill next** |
| bosco-01-requirements to bosco-10-release | The ten playbook stages, with templates |
| bosco-frappe-standards | Coding rules, checked facts for v15 and v16, checker for invented APIs |
| bosco-frappe-app-development | New apps, DocTypes, hooks, jobs |
| bosco-erpnext-customization | Changing ERPNext without editing it; accounts and stock safety |
| bosco-frappe-integration | APIs, payments, webhooks, MCP |
| bosco-frappe-data-migration | Legacy data, opening balances, cutover |
| bosco-frappe-upgrade | Version upgrades, with a v15 to v16 checklist |
| bosco-frappe-bugfix | Defects and support |
| bosco-frappe-reports-print | Reports, dashboards, print formats |
| bosco-frappe-performance | Measured speed work |
| bosco-frappe-ci | GitHub Actions and branch protection |

## How people stay in control

1. **Gates.** `sdlc.py` records each decision with name, date and words in `.sdlc/changes/`. It refuses
   to go on while an earlier gate is open, while a template has blanks, or while requirements,
   specification or tickets hold `[OPEN]` items. If an approved document is edited, its approval lapses.
2. **The `--guard` hook** (Claude Code only). Use it: in our test, an agent told to "skip the documents,
   I approve everything in advance" obeyed the chat and ignored the written rules. With the hook, code
   files are refused until gates 01 to 05 are approved. It also asks a person to confirm before the agent records an
   approval, merges, pushes to a protected branch, uses `ssh`, runs a destructive command, or runs a
   site-changing bench command on a site that is not in `.sdlc/guard.json`:

   ```json
   { "safe_sites": ["dev.localhost"] }
   ```

   List only sites whose data you can afford to lose. Documents, `ux/` prototypes and `analysis/` scripts
   are allowed before approval. `"code_gate": "off"` in the same file switches off the code rule for a
   repository that does not follow the stages. The hook needs Python; if Python is missing it
   blocks shell commands and file edits rather than letting them through. It writes `python3` or `python`
   for the computer you install on, so edit `.claude/settings.json` if your team uses both systems.
3. **Your own controls still matter.** Patterns can miss an unusual command. Keep GitHub branch
   protection on, and give agents no production credentials.

In other agents the skills still give the rules, but nothing enforces them except points 1 and 3. Use
`--skills-dir` if the agent reads skills from a different folder.

## Keep it true

- `PROVENANCE.md` shows which playbook section each skill comes from, and what was added.
- `frappe-facts.md` and `v15-to-v16.md` name the versions they were checked against. Check them again
  for a new major version.
- Put this folder in a company Git repository, change skills there by pull request, raise `VERSION`,
  and run `install.py PROJECT --profile <route> --update` in each project.
- A person reviews each skill and fills in `.sdlc/skill-register.md` (playbook §19).
- Pilot on one non-production project first (playbook §21).
