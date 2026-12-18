---
name: bosco-frappe-reports-print
description: Build or fix Frappe and ERPNext reports, dashboards, number cards, charts, print formats, letterheads and PDF output, with correct totals, user permissions and speed. Use when someone asks for a report, MIS, register, dashboard, invoice or payslip layout, PDF problem, or export to Excel in Frappe or ERPNext.
---

# Reports and print formats

**Needs:** approved tickets (`sdlc.py check 06`), and `bosco-frappe-standards` loaded.

## Reports

First check whether a standard report already answers the question, perhaps with filters. Then choose:

| Type | For |
|---|---|
| Report Builder | one DocType, columns and filters, no code |
| Query Report | simple fixed SQL |
| Script Report in our app | calculations, several sources, charts |

1. **Definition before code.** Write down each column, its source field, the formula, and which
   documents count: submitted only? returns? which date? which currency? Get one example worked out by
   the owner. That example is the test.
2. **Permissions.** Frappe filters rows by User Permissions only through Link columns in the result. If
   the report shows totals or leaves the Link out, restrict it in the query. `frappe.get_all` and
   raw SQL do not apply permissions. Test as a restricted user.
3. **Correctness.** Exclude cancelled and draft documents on purpose. Joining two child tables
   multiplies rows and doubles totals. For accounts and stock, read the ledgers as ERPNext's own
   reports do, and reconcile with one of them for the same period.
4. **SQL.** Parameters for values. Build optional conditions from a fixed list.
5. **Speed.** Filter dates in the query, aggregate in the database, no query per row. Very long reports
   can use Prepared Report, where users see results as of a past time.
6. Test an empty result, a single row, a large period and the Excel export.

## Print formats

1. Ask for the layout the customer uses now, the legal fields, languages, paper, letterhead and whether
   it goes on pre-printed paper. Legally required content comes from the customer or their
   accountant, with the source, never from memory.
2. Check the version: v16 does not allow new classic formats, and classic ones stop in v17. Use the
   format builder there. Jinja remains available in both.
3. Keep the format in our app as a standard format, so it is versioned.
4. Use `doc.get_formatted("grand_total")` for money and dates. No calculation in the template: totals
   come from the document.
5. Escape user text. Avoid loading images or fonts from outside.
6. Look at the real PDF, not the browser preview: the PDF generator lays pages out differently. Check
   one line, 60 lines over several pages, long names, zero and negative values, discount, return,
   draft and cancelled, and each language's script.

## Dashboards and number cards

Each number has a definition, an owner and a report behind it. They follow the same permission rules: a
card that shows the company's total to a branch user is a leak.

## Done when

The owner's example matches to the last digit, a restricted user sees only their own data, and the PDF or
screenshot is attached as evidence.
