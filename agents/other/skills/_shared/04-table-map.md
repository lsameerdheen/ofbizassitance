---
name: ofbiz-other-shared-table-map
skill_id: ofbiz-other.shared.table-map
parent_spec: OFBiz-OTHER-CS-1.0
clauses: [4.8]
role: shared
status: normative
description: Table map of the OFBiz Other agent - entities, keys, mounts and the tool that touches each table.
---

# Clause 4.8 — Table Map

Source: `ofbiz-knowledge/domains/other.md` and the per-table docs under
`ofbiz-knowledge/tables/`.

| Table | Primary key | Mount | Read by | Written by |
|-------|-------------|-------|---------|-----------|
| `uom` | `uom_id` | `/mcp/system` (write) · `/mcp/common` (read) | `create_uom`, `get_reference_data` | `createUom` |
| `uom_type` | `uom_type_id` | `/mcp/common` | `create_uom` (R-OTH-001) | — |
| `uom_conversion_dated` | (`uom_id`, `uom_id_to`, `from_date`) | `/mcp/system` · `/mcp/common` | `get_reference_data` | `createUomConversionDated` |
| `enumeration` | `enum_id` | `/mcp/system` · `/mcp/common` | `create_enumeration`, `get_reference_data` | `createEnumeration` |
| `enumeration_type` | `enum_type_id` | `/mcp/common` | `create_enumeration` (R-OTH-002) | — |
| `status_item` | `status_id` | `/mcp/system` · `/mcp/common` | `get_reference_data` | `createStatusItem` |
| `custom_time_period` | `custom_time_period_id` | `/mcp/accounting` · `/mcp/common` | `archive_record`, `get_reference_data` | `createCustomTimePeriod`, `updateCustomTimePeriod` |
| `period_type` | `period_type_id` | `/mcp/common` | `create_custom_time_period` | — |
| `temporal_expression` | `temp_expr_id` | `/mcp/system` · `/mcp/common` | `get_reference_data` | `createTemporalExpression` |
| `note_data` | `note_id` | `/mcp/system` · `/mcp/common` | `create_note`, `archive_record`, `_ensure_mutable` | `createNote` |
| `document` | `document_id` | `/mcp/content` · `/mcp/common` | `create_document_attribute`, `_ensure_mutable` | `createDocument` |
| `document_attribute` | (`document_id`, `attr_name`) | `/mcp/content` | — | `createDocumentAttribute` |
| `deliverable` | `deliverable_id` | `/mcp/common` | `create_deliverable` | `createDeliverable` |
| `job_sandbox` | `job_id` | `/mcp/system` · `/mcp/common` | `create_service_config` | `createJobSandbox` |
| `entity_sync` | `entity_sync_id` | `/mcp/system` · `/mcp/common` | `create_entity_sync_config` | `createEntitySync` |
| `entity_sync_include` | (`entity_sync_id`, `entity_or_package`) | `/mcp/system` | — | `createEntitySyncInclude` |
| any table | — | `/mcp/common` | `perform_find` (read-only) | — |

## Cross-domain rule

`perform_find` may read any table (Clause 7.1). No tool in this agent writes a
table outside the list above; a write to another domain's table is refused and
routed to that domain's agent.
