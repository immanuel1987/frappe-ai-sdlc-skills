---
name: bosco-09-security
description: BoscoSoft stage 09, security review. Defensive, read-only review of a Frappe or ERPNext change covering permissions, whitelisted methods, injection, file access, secrets, integrations, MCP exposure and dependencies, with findings by severity. Use for any change touching authentication, authorization, sensitive data, integrations or exposed APIs, when someone asks whether a Frappe app is secure, or when gate 09 is the next gate. Read-only.
---

# Stage 09: Security review (playbook §12, prompt I)

Defensive and read-only. Do not attack production or open real customer data. This is not a
penetration test or a certification, and finding nothing does not mean the application is secure.

**Entry:** `sdlc.py check 09` passes. §20 makes a full review mandatory for integrations, changes to
authentication or authorization, sensitive data flows and externally exposed APIs. For anything else,
do a short review of the diff with the same checklist.

## Do

1. Draw the trust boundaries: who can send what to which code, starting with guests.
2. Run `inventory.py` (in `bosco-04-architecture`) on the app. Examine every guest method,
   permission bypass, query built at runtime and outgoing call that the change adds or reaches.
3. For each whitelisted method ask: what if a logged-in portal user calls this directly with another
   customer's document name?
4. Prove each finding from the code path. Reproduce only on the safe site with invented data.

## Frappe checks

| Check | What to look for |
|---|---|
| Method access | `@frappe.whitelist()` only means "any logged-in user may call". The method must check the document: `doc.check_permission("write")` or `frappe.has_permission(..., throw=True)` |
| Verbs | methods that change data declare `methods=["POST"]` |
| Guests | `allow_guest=True` has a reason, validates input, returns the minimum, and is rate-limited |
| Bypass | `ignore_permissions`, `frappe.get_all`, `frappe.db.*`, `frappe.qb` and raw SQL do not apply the user's permissions |
| Hooks | `permission_query_conditions` (lists) and `has_permission` (documents) agree with each other |
| `has_permission` hook | v16 denies unless it returns True; on v15 returning None allows |
| Reports and exports | respect the user's access, including queries in script reports |
| Injection | values are passed as parameters; field and table names come from a fixed list |
| XSS | user text in HTML, Jinja or `frappe.msgprint` is escaped; `xss_safe` and `\| safe` are justified |
| SSRF | a URL that comes from a user or record is checked before the server calls it |
| Files | private attachments stay private; type and size are checked |
| Secrets | in Password fields or site config, never in code, fixtures, logs or client scripts |
| Webhooks in | signature checked before processing, and a repeated delivery is harmless |
| Server Scripts | who may write them, and is `server_script_enabled` really needed? |
| MCP | explicit authentication, least privilege, limited tools, audit log |
| Dependencies | known vulnerabilities, checked with the project's approved scanner |
| Recovery | backup, audit trail and incident contact exist |

## Exit

Fill `assets/security-findings.md`. Critical and High block release unless the security owner formally
accepts the risk in writing. Fixes return to stage 06 and are verified here. List what was not tested.
Submit gate 09 and stop.
