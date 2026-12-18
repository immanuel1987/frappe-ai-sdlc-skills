# Specification: {{title}}

<!-- Tags, in square brackets: CONFIRMED name date | VERIFIED path:line or command | ASSUMPTION | OPEN -->

Change: {{ID}} | Based on: {{requirement document, approved date}} | Frappe/ERPNext: {{exact versions}}

## Overview and objectives
{{short}}

## Scope, exclusions, assumptions
{{lists}}

## User roles and journeys
{{role by role, step by step}}

## Behaviour and business rules
| ID | Rule | REQ | Enforced where |
|---|---|---|---|
| BR-01 | {{rule, with the exact message shown when it fails}} | {{REQ}} | {{validate, before_submit, workflow}} |

## Screens and states
{{per screen: fields, actions, and the empty, loading, success, validation, error and not-permitted states}}

## Data model
### {{DocType}} ({{new, or existing with path}})
Naming: {{rule}} | Submittable: {{yes or no}} | Tree or single: {{no}} | Volume: {{rows per year}}

| Label | Fieldname | Type | Options | Mandatory | Default | Perm level | New or existing |
|---|---|---|---|---|---|---|---|
| {{label}} | {{fieldname}} | {{type}} | {{options}} | {{y/n}} | {{default}} | {{0}} | {{new, or path}} |

## APIs and integrations
{{method, caller, HTTP verb, inputs, output, errors, who may call; or "none"}}

## Permissions
| Role | Read | Create | Write | Submit | Cancel | Delete | Report/export | Row restriction |
|---|---|---|---|---|---|---|---|---|
| {{role}} | {{y}} | {{y}} | {{y}} | {{n}} | {{n}} | {{n}} | {{n}} | {{own company only}} |

## Workflow and validation
{{states, transitions, who may move each}}

## Reports, print formats, notifications, audit
{{each with its REQ, or "none"}}

## Existing data and migration
{{what happens to records that already exist}}

## Non-functional requirements
{{numbers, from the requirements}}

## Acceptance criteria and test seams
| AC | Behaviour observed | Seam (where a test sees it) |
|---|---|---|
| {{AC-01}} | {{result}} | {{document event, API, report, screen}} |

## Trace
| REQ | Specification items |
|---|---|
| {{REQ-01}} | {{BR-01, DocType X}} |

## Open questions and dependencies
{{with owners, or "none"}}
