---
name: ofbiz-other-assets-domain
skill_id: ofbiz-other.assets.domain
parent_spec: OFBiz-OTHER-CS-1.0
role: asset
status: todo-review
description: Authored other-domain notes - table catalogue, mount map, service substitutions and TODO-REVIEW guard-rails.
---

# Other (Misc / Reference Data) Domain — Source Notes

`docdev/other_domain.md` attaches **only a table catalogue** (`other.md`) and no
business-operations/rules section. This asset is authored from that catalogue,
the per-table docs under `ofbiz-knowledge/tables/`, and the generated MCP tools
in `ofbiz-mcp/src/apiserver/ofbiz_mcp/tools/{system,content,common,accounting}.py`.
Every derived rule and every substitution below is `TODO-REVIEW` until a domain
expert signs off.

## 1 — Table catalogue (in scope)

| Table | Primary key | Used for |
|-------|-------------|----------|
| `uom` | `uom_id` | unit of measure (KG, BOX, …) |
| `uom_type` | `uom_type_id` | classification of a UOM (R-OTH-001 target) |
| `uom_conversion_dated` | (`uom_id`, `uom_id_to`, `from_date`) | date-ranged conversion factor |
| `geo` | `geo_id` | geographic reference (country / state / county) |
| `enumeration` | `enum_id` | value inside an enumeration type |
| `enumeration_type` | `enum_type_id` | grouping of enumeration values (R-OTH-002 target) |
| `status_item` | `status_id` | status code inside a status type |
| `status_type` | `status_type_id` | grouping of status items |
| `custom_time_period` | `custom_time_period_id` | named, date-ranged accounting period |
| `period_type` | `period_type_id` | classification of a custom time period |
| `temporal_expression` | `temp_expr_id` | date / recurrence expression (R-OTH-004) |
| `note_data` | `note_id` | append-only note (R-OTH-005) |
| `document` | `document_id` | document header |
| `document_attribute` | (`document_id`, `attr_name`) | document metadata |
| `deliverable` | `deliverable_id` | named output attachable to work |
| `job_sandbox` | `job_id` | scheduled service configuration |
| `entity_sync` | `entity_sync_id` | replication configuration header |
| `entity_sync_include` | (`entity_sync_id`, `entity_or_package`) | tables included in a sync |

Out of scope: every table owned by another domain agent (order, party, product,
accounting transactions, shipment, facility / inventory, marketing, content,
human resources, security, work effort). This agent may **read** them through
`performFind` (Clause 7.1) but never writes them.

## 2 — Mount map

The domain is the "everything else" bucket, so its services are spread across the
existing domain mounts. `MCP_BASE_URL` is required at import.

| Operation | Mount | Service |
|-----------|-------|---------|
| Create UOM / conversion | `/mcp/system` | `createUom`, `createUomConversionDated` |
| Create enumeration / status item | `/mcp/system` | `createEnumeration`, `createStatusItem` |
| Create temporal expression | `/mcp/system` | `createTemporalExpression` |
| Create custom time period | `/mcp/accounting` | `createCustomTimePeriod`, `updateCustomTimePeriod` |
| Append note | `/mcp/system` | `createNote` |
| Create document / attribute | `/mcp/content` | `createDocument`, `createDocumentAttribute` |
| Create deliverable | `/mcp/common` | `createDeliverable` |
| Create service configuration | `/mcp/system` | `createJobSandbox` |
| Create entity-sync configuration | `/mcp/system` | `createEntitySync`, `createEntitySyncInclude` |
| Any read / existence check | `/mcp/common` | `performFind` |

> Pre-existing quirk: the generated `system.py` registers its tools on
> `shipment_mcp`. Tool calls still target `/mcp/system`, so `_call("system", …)`
> is correct.

## 3 — Service substitutions

| # | Original assumption | Substitution | Reason |
|---|---------------------|--------------|--------|
| OT-1 | all reference services on one `/mcp/common` mount | split across `/mcp/system`, `/mcp/accounting`, `/mcp/content`, `/mcp/common` | the generated services live on four mounts |
| OT-2 | `createNoteData` service | `createNote` then read `NoteData` back for `noteId` | no `createNoteData` / `NoteData` tool exists |
| OT-3 | `createServiceConfig` service | `createJobSandbox(jobId, serviceName, poolId, runTime, …)` | no `createServiceConfig` tool exists |
| OT-4 | `createEnumeration` / `createCustomTimePeriod` / `createEntitySync` accept the primary key | write then read back and return the generated key | those services generate their own key |
| OT-5 | an archive / delete service for reference tables | `archive_record` closes a `CustomTimePeriod` (`isClosed=Y`) or writes an `OTH_ARCHIVED::<entity>::<record_id>` `NoteData` marker; the row is never deleted | no archive / delete service exists (Clause 8.1) |
| OT-6 | `findCustomTimePeriod` / `findNoteData` / `findDocument` / `findUom` / … | `performFind(entityName, …)` via `_find_rows` | no per-table find tools are generated |

## 4 — Derived guard-rails (TODO-REVIEW)

`other.md` states **no business rules**. These are structural invariants derived
from OFBiz entity semantics:

| Rule | Meaning | Status |
|------|---------|--------|
| R-OTH-001 | `uom.uom_type_id` must reference an existing `uom_type` | TODO-REVIEW |
| R-OTH-002 | `enumeration.enum_type_id` must reference an existing `enumeration_type` | TODO-REVIEW |
| R-OTH-003 | `custom_time_period.from_date < thru_date` when both set (also UOM conversion windows) | TODO-REVIEW |
| R-OTH-004 | a `temporal_expression` must resolve to at least one date | TODO-REVIEW |
| R-OTH-005 | `note_data` is append-only; never updated or deleted | TODO-REVIEW |
| R-OTH-IMM | records in `*_ARCHIVED` are read-only except via reversal | common |
| R-OTH-000 | all writes require `approval_required=true` (`performFind` excepted) | common |

## 5 — Runtime

- Frontend `:5173` → `server.py` FastAPI `:8100` (`PORT`).
- Thread key `user:<user_id>:other`; Qdrant collection `ofbiz_other_memories`.
- 4-worker agent pool (`AGENT_POOL_SIZE`), Redis checkpointer + Qdrant store.
- The `lookup` subagent is strictly read-only (only `perform_find`).
- `interrupt_on`: `create_service_config`, `create_entity_sync_config`,
  `archive_record`.
