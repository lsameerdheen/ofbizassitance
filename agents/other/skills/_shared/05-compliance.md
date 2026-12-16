---
name: ofbiz-other-shared-compliance
skill_id: ofbiz-other.shared.compliance
parent_spec: OFBiz-OTHER-CS-1.0
clauses: [9]
role: shared
status: normative
description: Compliance note for the OFBiz Other agent - free text, append-only notes, configuration change control, cross-domain writes and segregation of duties.
---

# Clause 9 — Compliance: Free Text, Configuration Control & Boundaries

`docdev/other_domain.md` attaches no compliance section, but the Other bucket is
where free text, scheduled work and replication configuration live. These
controls are therefore mandatory, not advice.

## 9.1 — Free text never enters memory

Notes, documents, descriptions and comments are free text and may contain
personal or commercially sensitive information.

| Data class | Examples | Handling |
|-----------|----------|----------|
| Note text | `note_data.note_info` | never echoed by a tool; never in the digest (R-OTH-005) |
| Document content | `document.document_text`, `document_location` | never echoed; never in the digest |
| Descriptions | `enumeration.description`, `uom.description`, `status_item.description` | redacted from rows |
| Party data | name / contact fields on a joined row | redacted by `_PII_KEYS` |
| Identifiers | `uom_id`, `enum_id`, `status_id`, `document_id`, `job_id` | opaque IDs only in the digest |

`memorycompress.MemoryDigest` carries opaque IDs only; `_redact()` drops free
text from `get_reference_data` and `perform_find` rows.

## 9.2 — Notes are append-only evidence

R-OTH-005 makes `note_data` an evidence log. The agent exposes **create only**.
A correction is a new note, never an edit or a delete. This preserves the audit
trail the archive marker (Clause 8.1) relies on.

## 9.3 — Configuration change control

`job_sandbox` and `entity_sync` change how the ERP runs scheduled work and how
it replicates data. Both are approval-gated by R-OTH-000 and additionally
require human confirmation via `interrupt_on`. A wrong job or sync configuration
is an availability and data-integrity incident, not a data-entry error.

## 9.4 — No cross-domain writes

The Other agent writes only its own reference tables. A write that touches
another domain's table MUST be routed to that domain's agent: each domain owns
its own rules, and R-OTH-* does not cover them. `archive_record` refuses any
entity outside the other-domain allow-list.

## 9.5 — Terminal actions need confirmation

`archive_record` is terminal for the reference record: it closes a
`custom_time_period` or writes an `OTH_ARCHIVED::…` marker, after which the row
is read-only (R-OTH-IMM). It requires an explicit target and an explicit human
confirmation, and it never deletes the row.

## 9.6 — Segregation of duties

- The login that requests a service / entity-sync configuration SHOULD differ
  from the login that approves it.
- An archive request SHOULD be confirmed by someone other than the requester
  when the record is safety- or finance-relevant (periods, statuses).
- `perform_find` is read-only and can be delegated freely; writes cannot.
