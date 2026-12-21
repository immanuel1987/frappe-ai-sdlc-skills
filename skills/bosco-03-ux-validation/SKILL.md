---
name: bosco-03-ux-validation
description: BoscoSoft stage 03, UI/UX validation. Checks and chooses the user experience for Frappe Desk forms, workspaces, dashboards, portal pages, web forms, Vue screens and mobile use before full implementation, with screenshots or prototypes as evidence. Use when a change adds or alters a screen, when someone asks for a wireframe, mockup or UX review, or when gate 03 is the next gate.
---

# Stage 03: UI/UX validation (playbook §6, prompt D)

Find out whether people can do the job before paying for the full build. The existing product design
is the baseline. UX skills advise; they do not change approved scope. The approved UI and Vue
companions are listed in `bosco-sdlc/references/skill-governance.md`.

**Entry:** `sdlc.py check 03` passes. If no screen changes, ask a person to mark it: `sdlc.py na 03`.

## Do

1. State the user, the main task, the device and the journey for each screen.
2. Look at the screens that exist. Desk already provides forms, lists, child tables, workspaces and
   dialogs. Prefer them; a custom page must earn its upkeep and must survive upgrades.
3. If the right design is uncertain and matters, make alternatives that differ in structure, not in
   colour. Three is a technique, not a duty. For a small change, one annotated screenshot is enough.
4. Use realistic data: long names, hundreds of rows, missing values, the customer's languages.
5. Check against the list below and record the result in `assets/ux-review.md`.
6. Attach real evidence. If you cannot run a browser, say so and ask for screenshots. Never
   describe a screen as if you had seen it.

## Checklist

- desktop, tablet and phone widths; touch targets, safe areas, scrolling
- clear hierarchy, labels, navigation; no unnecessary steps
- keyboard use, visible focus, contrast, readable text
- empty, loading, success, validation, error and not-permitted states
- long labels and large data sets
- motion has a purpose and respects reduced-motion settings

## Exit

Each screen has evidence, a recorded choice with its trade-offs, and the feedback received. A design
that needs new scope goes back to stage 02. Submit gate 03 with the evidence files and stop.
