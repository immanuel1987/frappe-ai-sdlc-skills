---
name: bosco-erpnext-customization
description: Change how ERPNext or another installed Frappe app behaves without touching its source, using settings, Custom Fields, Property Setters, workflows, client scripts, doc_events, controller extension and fixtures, with special care for accounting and stock. Use for any request to customize Sales Invoice, Item, Payroll or another standard DocType, add a field, change a validation, print or approval, and on the customization route of bosco-sdlc.
---

# ERPNext customization

**Needs:** approved tickets (`sdlc.py check 06`), and `bosco-frappe-standards` loaded.

Each customization is something the customer carries through every upgrade. Use the highest option in
this list that meets the requirement, and say why those above it do not.

1. **Standard feature or setting.** Read the Settings DocTypes and the module first.
2. **Configuration:** roles, User Permissions, Workflow, Notification, Assignment Rule, Print Format.
3. **Custom Field or Property Setter,** exported to our app.
4. **Client script in our app** (`doctype_js`): convenience only, never the only check.
5. **`doc_events`** in our `hooks.py`: adds rules without replacing any.
6. **Controller extension:** v16 `extend_doctype_class`; v15 `override_doctype_class`.
7. **`override_whitelisted_methods`:** replaces a server method completely. Last resort.

Never edit ERPNext's files, and do not copy a standard function into our app to change one line
unless the ADR accepts that every upgrade must compare it again.

## Before changing a standard DocType

- Read its controller and parents. Sales Invoice inherits from `SellingController`,
  `StockController` and `AccountsController` in `erpnext/controllers`.
- Look for other customizations on it: other apps' `doc_events` and overrides, Custom Fields, Client
  Scripts, Server Scripts, Workflow. Two apps overriding the same class: only the last one is used.
- Check that the field does not already exist under another label.

## How to do it

**Fields.** Keep the definitions in the app, one way per app:
- "Export Customizations" in Customize Form, which writes `custom/<doctype>.json` in the module, with
  "Sync on Migrate". Exporting permissions as well replaces the site's permissions on every sync.
- or filtered fixtures: `fixtures = [{"dt": "Custom Field", "filters": [["module", "=", "Our Module"]]}]`
- or `create_custom_fields({...})` from `after_install` and a patch, for existing sites.

**Events.** The handler receives `(doc, method=None)`. Keep it short and call a service function.
Change fields in `validate`; after `on_submit` the document is already saved.

**Extension class.** Call `super()` for every method you extend, and keep its return value.

**Server Scripts and Client Scripts made on the site** are not reviewed, tested or versioned. Use them
only if a person accepts that, and export them.

## Accounting and stock

These ledgers are legal records.

- Never insert, change or delete `GL Entry`, `Payment Ledger Entry` or `Stock Ledger Entry` directly,
  by ORM, SQL or patch. Post through the document, and correct by cancelling, a reversing entry,
  Stock Reconciliation, or ERPNext's own tools (`Repost Item Valuation`, `Repost Accounting Ledger`).
- Do not bypass a closed period, frozen date or negative-stock setting to make an error go away. It
  is there for someone: ask the finance owner.
- A change to tax, rate, valuation, exchange or rounding needs an example calculated by the
  customer's accountant as the acceptance test.
- Test submit, cancel, amend, return and partial payment. Assert that debit equals credit, and
  compare stock value with the accounts.
- Tax and statutory rules: never from memory. Ask for the source, and note its date.

## Done when

- a new site with only our apps installed behaves as specified, so nothing lives only on one site
- standard behaviour outside scope is unchanged, shown by a regression test
- the list of customizations (what, why, which standard code it depends on) is updated for the next
  upgrade, in the repository's docs
