---
name: ofbiz-other-shared-terms
skill_id: ofbiz-other.shared.terms
parent_spec: OFBiz-OTHER-CS-1.0
clauses: [2]
role: shared
status: normative
description: Glossary of reference-data terms used by the OFBiz Other agent.
---

# Clause 2 — Terms

| Term | Meaning |
|------|---------|
| **reference data** | Catalogue rows other domains point at: UOM, geo, enumeration, status item, custom time period, temporal expression. |
| **UOM** | A `uom` row: a unit of measure such as KG or BOX. `uom_id` is its primary key. |
| **UOM type** | A `uom_type` row that classifies a UOM. R-OTH-001 requires it to exist. |
| **UOM conversion** | A `uom_conversion_dated` row: a date-ranged multiplier `uom_id → uom_id_to`. |
| **enumeration type** | An `enumeration_type` row that groups enumeration values. R-OTH-002 requires it to exist. |
| **enumeration** | An `enumeration` row: one value inside an enumeration type (`enum_type_id` + `enum_code`). |
| **status item** | A `status_item` row: one status code inside a status type. |
| **custom time period** | A `custom_time_period` row: a named, date-ranged accounting period. |
| **temporal expression** | A `temporal_expression` row that resolves to one or more dates (R-OTH-004). |
| **note** | A `note_data` row. Append-only: it is never updated or deleted (R-OTH-005). |
| **document** | A `document` row plus optional `document_attribute` metadata. |
| **deliverable** | A `deliverable` row: a named output that can be attached to work. |
| **service / job configuration** | A `job_sandbox` row that schedules an OFBiz service. |
| **entity-sync configuration** | An `entity_sync` row (plus `entity_sync_include`) that configures replication. |
| **performFind** | The read-only OFBiz generic find service; the only tool the `lookup` subagent has. |
| **archive marker** | The `NoteData` note named `OTH_ARCHIVED::<entity>::<record_id>` written by Clause 8.1. |
| **archived** | A record that is closed (`custom_time_period.is_closed = Y`) or carries an archive marker; it is read-only (R-OTH-IMM). |
| **reversal** | An explicit, approved undo of an archive. This agent does not implement one; it refuses. |
