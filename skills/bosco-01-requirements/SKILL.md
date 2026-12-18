---
name: bosco-01-requirements
description: BoscoSoft stage 01, requirement discovery. Turns a customer email, meeting notes, WhatsApp message, support ticket or rough idea into an approved Requirement Clarification Document by questioning, without designing or coding. Use when a Frappe or ERPNext request arrives, when requirements are vague or contradictory, or when gate 01 is the next gate.
---

# Stage 01: Requirement discovery (playbook §4, prompt A)

Act as a senior business analyst. The aim is a baseline the customer recognises as their need. A
wrong requirement costs far more later than a question does now, so do not design or implement here.

**Entry:** a change opened with `sdlc.py start`, and `.sdlc/project-context.md`.

## Do

1. Read everything supplied: messages, process documents, screenshots, sample data. Then look at
   the system: does installed ERPNext already do this? Check the DocType and settings in the source
   or on a site. Telling the customer "standard ERPNext covers this" is often the best result, but
   only with a path as proof.
2. Sort every statement into confirmed, assumption or open, using the master skill's tags.
3. Ask about what is missing. Cover each area below; skip one only if you can say why it does not
   apply.
   - business problem, outcome wanted, how success is measured
   - users, roles, how often, how many records
   - current workflow and expected workflow, step by step
   - rules, validations, exceptions, approval paths, cancel and amend behaviour
   - data, reports, print formats, notifications, languages
   - integrations: which system, which direction, who owns it
   - permissions: who may see, create, edit, submit, cancel, export; branch or company separation
   - audit, privacy, performance, availability, mobile use
   - existing data: migrate, correct, or leave
4. Ask in one batch, most important first. Give an example for each question, so that a
   non-technical person can answer. Follow up on answers that raise new questions.
5. Fill `assets/requirement-clarification.md`. Write each acceptance criterion so that a tester can
   say pass or fail: "Given, when, then", with real values.

## Exit

- every functional requirement has an ID (`REQ-01`), an origin tag and at least one acceptance criterion
- exclusions are written down
- no `[ASSUMPTION]` or `[OPEN]` is left on anything material; the rest have an owner
- you added nothing the requester did not ask for; ideas go under "Suggestions, not in scope"

Submit gate 01 and stop. The requester or product owner approves.
