---
name: bosco-frappe-integration
description: Connect Frappe or ERPNext to other systems, covering REST APIs, payment gateways, webhooks in and out, scheduled synchronisation, SSO, file exchange, e-invoicing providers, mobile app backends and exposing Frappe through MCP, with authentication, timeouts, retries, idempotency and reconciliation. Use when another system sends data to or receives data from Frappe, and on the integration route of bosco-sdlc.
---

# Frappe integration

**Needs:** approved tickets (`sdlc.py check 06`), and `bosco-frappe-standards` loaded. A full security
review (stage 09) is mandatory for every integration.

## The contract comes first

Fill `assets/integration-contract.md` from the other system's **current official documentation** or a
sandbox response you saw, with the link and date. Never write an endpoint, field, status or signature
method from memory: they change, and a wrong one often fails only in production. No documentation
means `[OPEN]`.

## Build for failure

The network will fail after the other side did the work and before you heard about it.

- **Timeout** on every call. On v15, `frappe.integrations.utils.make_post_request` and its relatives
  accept no timeout and set none, so use `requests` with `timeout=(connect, read)` there.
- **Not inside `validate` or `on_submit`.** A slow partner would block the user and hold database
  locks, and a rollback cannot recall a message. Save the intent, then
  `frappe.enqueue(..., enqueue_after_commit=True)`.
- **Idempotency.** Send the same key with each retry of the same operation, and store the partner's
  reference in a unique field.
- **Retry.** Frappe's own session already retries some failures (`get_request_session` in
  `frappe/utils/__init__.py`): read it before adding more. Retry timeouts, 429 and 5xx, with growing pauses and a limit. Do not retry other 4xx: correct
  the data. For payments, ask for the status before sending again.
- **Log** each exchange: direction, time, reference, status, error. Remove secrets and personal data.
- **Visible failures:** a list where a user sees what failed and can send it again.
- **Reconciliation:** a scheduled comparison of both systems, because messages do get lost.

## Incoming calls and webhooks

- Prefer an authenticated API user with only the roles it needs, not a guest method.
- If the partner cannot log in: `@frappe.whitelist(allow_guest=True, methods=["POST"])`, with
  `@rate_limit(...)` below it, and check the signature over the **raw body**
  (`frappe.request.get_data()`) with `hmac.compare_digest` before parsing anything.
- Store the event by its unique ID, answer quickly, process in a job. The same event twice changes
  nothing, and events may arrive in the wrong order.
- Do not trust an amount or status in the message if the partner offers a status call.
- Run with a named integration user. `frappe.set_user("Administrator")` removes every check.

## Outgoing webhooks

Frappe has a Webhook DocType. With a secret it signs the body in the `X-Frappe-Webhook-Signature`
header (base64 of HMAC-SHA256; check `get_webhook_headers` in your version). Use it before writing
your own.

## Secrets

Password fields, read with `doc.get_password("api_secret")`, or site config. Never in code, fixtures,
logs, tickets or prompts. Separate keys for sandbox and production. Ask a person to enter them.

## MCP exposure

Choose a short list of tools, each with a named user, least privilege and server-side permission
checks. Start read-only. Log every call. A generic "run any method" or "run SQL" tool gives away the
whole site.

## Done when

Tests with a fake partner cover success, timeout, duplicate, wrong signature, rejected data and
out-of-order events; one run against the real sandbox is recorded; reconciliation works; and the
runbook says who to call when the partner is down. Tests never call a live system.
