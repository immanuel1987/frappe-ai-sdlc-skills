---
name: bosco-02-specification
description: BoscoSoft stage 02, specification. Turns the approved requirement baseline into an implementation-ready functional and technical specification for Frappe or ERPNext, covering DocTypes, workflows, permissions, APIs, UI states, acceptance criteria and test seams. Use after gate 01 is approved, when someone asks for a spec, FRD, SRS or technical design of an agreed requirement, or when gate 02 is the next gate.
---

# Stage 02: Specification (playbook §5, prompt B)

Write what will be built, precisely enough that design, tickets, code and tests all follow from it.

**Entry:** `sdlc.py check 02` passes. Use only approved requirements and what you inspected in the project.

## Do

1. Inspect what exists before proposing anything new: the DocTypes, reports, hooks and custom
   fields near this change. Read the DocType JSON, not your memory of it.
2. For each requirement choose the smallest mechanism that meets it: standard feature or setting,
   then configuration, then customization, then new code. Say which and why.
3. Fill `assets/feature-specification.md`. For every DocType list field label, fieldname, type,
   options, mandatory, default and permission level. Mark each field *existing* (with path) or *new*.
4. Describe every state: draft, submitted, cancelled, amended; empty, loading, error, not permitted.
5. Name the test seams: the public behaviour where a test will observe each rule, such as
   "submitting an Admission without a guardian raises a validation error".
6. Trace both ways. Every REQ appears in the specification, and every item in it points to a REQ.
   An item with no REQ is an addition nobody asked for: remove it, or ask.

Missing detail is marked `[OPEN]` with an owner. If it is material, go back to stage 01 for that point.

## Exit

- trace table complete in both directions
- permissions stated per role and per action, and enforced on the server
- every "existing" claim has a path
- confirmed requirements, assumptions and proposals can be told apart

Submit gate 02 and stop. The product owner approves.
