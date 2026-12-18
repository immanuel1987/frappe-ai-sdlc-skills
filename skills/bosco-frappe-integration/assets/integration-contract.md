# Integration contract: {{system}} and {{our app}}

Documentation: {{link, version, date read}} | Partner contact: {{name}} | Sandbox: {{address}}

| Item | Value | Source |
|---|---|---|
| Purpose and direction | {{in, out, both}} | {{tag}} |
| Authentication | {{method; where the secret is kept, never the secret}} | {{doc section}} |
| Limits | {{rate, size, hours}} | {{doc section}} |
| Master for each record | {{which system wins}} | {{tag}} |

## Operations
| Operation | Verb and path or event | Trigger | Idempotency key | Timeout | Retry |
|---|---|---|---|---|---|
| {{name}} | {{path}} | {{when}} | {{field}} | {{seconds}} | {{rule}} |

## Field mapping
| Ours (DocType.field) | Theirs | Conversion | Required | If missing or unknown |
|---|---|---|---|---|
| {{field}} | {{field}} | {{date, currency, code}} | {{y/n}} | {{action}} |

## Errors
| Their code | Meaning | What we do |
|---|---|---|
| {{code}} | {{meaning}} | {{retry, correct, alert}} |

## Reconciliation and outage
{{what is compared, how often, who acts, how the business continues meanwhile}}
