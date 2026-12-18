---
name: bosco-frappe-data-migration
description: Move data into Frappe or ERPNext from Tally, Excel, a legacy database or another ERP, and bulk-correct existing data, with profiling, field mapping, opening balances, rehearsals, reconciliation and cutover. Use when someone mentions importing masters, opening stock or balances, legacy data, data cleanup or cutover, and on the data-migration route of bosco-sdlc. For moving to a newer Frappe or ERPNext version use bosco-frappe-upgrade.
---

# Data migration into Frappe / ERPNext

**Needs:** approved tickets (`sdlc.py check 06`), and `bosco-frappe-standards` loaded.

The measure of success is that the customer's accountant and storekeeper recognise their own numbers.

## 1. Know the source

Ask for a read-only copy, never access to the live legacy system. It holds real customer data: keep it
on approved machines, out of git, prompts and tickets. Work from counts, structure and masked samples.

Profile each table or sheet with a script in `analysis/`, and report: rows, blank keys, duplicates, broken
references, date and number formats, encoding, totals. Show the problems to the owner. The business
decides how to clean its data. Do not repair, merge or invent values quietly.

## 2. Agree the scope

- Which masters, and only active ones?
- Usually: masters, **opening balances** and open documents, with history kept readable in the old
  system. Importing years of transactions is slow and must pass today's rules. Ask what the history
  is really for.
- Cutover date, and who freezes the old system.

## 3. Map

Fill `assets/data-mapping.md`: each target field with its source, conversion and default. Read target
fields from the DocType JSON and the site's Custom Fields. A mandatory field with no source is a
question for the owner, not a default you choose. Keep the old ID in a custom field on each record:
it makes reruns and tracing possible.

## 4. Load in dependency order

A typical order; confirm it from the Link fields: company and chart of accounts, cost centers, fiscal
years, warehouses, units, groups, items, customers and suppliers, addresses and contacts, price
lists, then opening balances, then open documents.

| Data | Use |
|---|---|
| Simple masters | Data Import in Desk, or `bench --site <site> data-import --file <f> --doctype <d> --type Insert` (check `--help`) |
| Complex or repeated loads | a script in our app that uses documents, in batches |
| Opening receivables and payables | Opening Invoice Creation Tool |
| Opening stock | Stock Reconciliation |
| Other opening balances | opening Journal Entry |

- Go through `doc.insert()` and `doc.submit()`. Direct SQL skips validation, naming and ledgers.
- A rerun updates or skips: look up the old ID first.
- Commit per batch, log each rejected row with its reason, and never drop a row silently.
- Stop e-mails, webhooks and integrations first, so that customers do not receive old invoices.
- `ignore_validate`, `ignore_mandatory` and similar flags need a person's approval per field.

Correcting data already in ERPNext: submitted documents and ledgers follow the rules in
`bosco-erpnext-customization`. Other corrections are a patch or script with a dry run that first
prints what it would change, and a saved copy of the old values.

## 5. Prove it

Fill `assets/reconciliation.md` after every rehearsal:
rows read = created + updated + skipped + rejected, for each DocType; trial balance, receivables and
payables per party, stock quantity and value per warehouse, each against the old system; and a random
sample compared field by field by the customer.

A difference is explained and accepted by name, or it blocks cutover. "Rounding" is a claim to
prove. Rehearse in full at least twice, and time it: the time decides the cutover window.

## 6. Cutover

A person runs it from a written runbook: freeze the old system, final extract, **verified backup**,
load, reconcile, business sign-off, open to users. State the point of no return and the way back.
Gate 10 covers this.
