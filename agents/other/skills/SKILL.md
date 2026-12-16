---
name: ofbiz-other-domain
skill_id: ofbiz-other.router
description: >
  OFBiz "everything else" domain skill set: reference data (units of measure
  and conversions, geo, enumeration and status types, custom time periods,
  temporal expressions), documents (notes, documents, document attributes,
  deliverables), service / job and entity-sync configuration, read-only
  cross-domain performFind lookups, and archival of reference records. Includes
  the R-OTH guard-rails (TODO-REVIEW) derived from the OFBiz table catalogue.
---

# Other (Misc / Reference Data) Domain Skills

## Overview

The Other domain is the OFBiz "everything else" bucket. It owns the reference
catalogues that every other domain points at, the note / document store, the
service-engine configuration and the read-only cross-domain search window. No
business-operation rules are attached to it, so every R-OTH rule below is
**derived** and marked `TODO-REVIEW`.

`docdev/other_domain.md` attaches only a table catalogue (`other.md`). This
skill set therefore documents the structural invariants the agent enforces and
never invents business arithmetic.

## Routes

| Route | Subagent | Clauses | Scope |
|-------|----------|---------|-------|
| `reference` | `subagents/reference_agent.py` | 5.1, 5.2 | UOM / geo / enumeration / status types; custom time period and temporal expression |
| `documents` | `subagents/documents_agent.py` | 6.1, 6.2 | notes, documents, document attributes, deliverables; service / job and entity-sync config |
| `lookup` | `subagents/lookup_agent.py` | 7.1 | strictly read-only cross-domain `performFind` |
| `router` | — | cross-cutting | policy / guard-rail reference |
| closure | orchestrator | 8.1 | archive one explicit reference record |

`_SKILL_FOR` resolves a route to exactly one clause file:

| Route | Skill file |
|-------|-----------|
| `reference` | `skills/05-reference/05.1-reference-lookup.md` |
| `documents` | `skills/06-documents/06.1-note-document.md` |
| `lookup` | `skills/07-lookup/07.1-perform-find.md` |
| `router` | `skills/SKILL.md` |

Clause 8.1 is orchestrator-owned and always acts on **one** explicit record
(`skills/08-closure/08.1-archive.md`).

## Approval gates

`approval_required` is true for:

- `create_note_data`
- `create_document`
- `create_custom_time_period`
- `create_temporal_expression`
- `create_uom`
- `create_enumeration`
- `archive_record`

Read-only `performFind` through the `lookup` route does **not** require approval.

Human confirmation (`interrupt_on` in `agent.py`) is additionally required for:

- `create_service_config` — a scheduled job changes how the ERP runs
- `create_entity_sync_config` — replication configuration
- `archive_record` — terminal for the reference record

## Guard-rails (TODO-REVIEW)

`other.md` states **no business rules**. The following structural invariants are
derived and MUST be signed off before they are treated as normative:

| Rule | Meaning | Status |
|------|---------|--------|
| R-OTH-001 | `uom.uom_type_id` must reference a valid `uom_type` | TODO-REVIEW |
| R-OTH-002 | `enumeration.enum_type_id` must reference a valid `enumeration_type` | TODO-REVIEW |
| R-OTH-003 | `custom_time_period.from_date < thru_date` when both set | TODO-REVIEW |
| R-OTH-004 | a `temporal_expression` must resolve to at least one date | TODO-REVIEW |
| R-OTH-005 | `note_data` is append-only; never updated or deleted | TODO-REVIEW |
| R-OTH-IMM | records in `*_ARCHIVED` are read-only except via reversal | common |
| R-OTH-000 | all writes require `approval_required=true` (performFind excepted) | common |

## Service substitutions (OT-1 / OT-2)

| Operation | Services actually called | MCP mount |
|-----------|--------------------------|-----------|
| Reference | `createUom`, `createUomConversionDated`, `createEnumeration`, `createStatusItem`, `createTemporalExpression` | `/mcp/system` |
| Time period | `createCustomTimePeriod`, `updateCustomTimePeriod` | `/mcp/accounting` |
| Documents | `createNote`, `createDocument`, `createDocumentAttribute` | `/mcp/system` · `/mcp/content` |
| Deliverable | `createDeliverable` | `/mcp/common` |
| Service config | `createJobSandbox` (there is no `createServiceConfig`) | `/mcp/system` |
| Entity sync | `createEntitySync`, `createEntitySyncInclude` | `/mcp/system` |
| Lookup | `performFind` | `/mcp/common` |

## Hard boundaries

- The `lookup` subagent is **strictly read-only**: its tool group contains only
  `perform_find`.
- The agent writes only its own reference tables. A write that touches a
  specific domain's table belongs to that domain's agent.
- `archive_record` never deletes a row; it closes a `CustomTimePeriod`
  (`isClosed=Y`) or writes an append-only `NoteData` marker.
- Note text, document text and descriptions are free text and never enter the
  memory digest (R-OTH-005).

## Files

- `MANIFEST.yaml` — spec id `OFBiz-OTHER-CS-1.0`, shared files and clause groups
- `_shared/00..05` — overview, terms, guard-rails, formulas, table map, compliance
- `05-reference/` — 5.1 reference lookup, 5.2 time period / temporal expression
- `06-documents/` — 6.1 note / document / deliverable, 6.2 service config
- `07-lookup/` — 7.1 performFind
- `08-closure/` — 8.1 archive
- `assets/other-domain.md` — table catalogue, mount map and service substitutions
