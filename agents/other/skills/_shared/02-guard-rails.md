---
name: ofbiz-other-shared-guard-rails
skill_id: ofbiz-other.shared.guard-rails
parent_spec: OFBiz-OTHER-CS-1.0
clauses: [4.1, 4.2, 4.3, 4.4, 4.5, 4.6]
role: shared
status: todo-review
description: Normative guard-rails of the OFBiz Other agent - R-OTH-001 … R-OTH-005, R-OTH-IMM, R-OTH-000, read-only lookup and PII handling.
---

# Clause 4 — General Requirements (Guard-Rails)

> **TODO-REVIEW** — `docdev/other_domain.md` attaches **no domain rule file**.
> `other.md` is a table catalogue only. Every R-OTH-001 … R-OTH-005 rule in this
> file is **derived from OFBiz entity semantics** and MUST be signed off by a
> domain expert before it is treated as normative. The rule identifiers are
> stable; the semantics are provisional. R-OTH-IMM and R-OTH-000 are `common`
> rows: they restate the read-only and approval policy every domain agent uses.

## 4.1 — Service invocation

**4.1.1** Every state-changing skill SHALL be executed within the OFBiz service
engine (**[TX]**); the tool layer never writes a table directly.

**4.1.2** Operations SHALL use the generated services on the correct mount
(OT-1): `/mcp/system` for UOM / enumeration / status / temporal expression /
note / job / entity sync, `/mcp/accounting` for custom time periods,
`/mcp/content` for documents, `/mcp/common` for `performFind` and deliverables.

**4.1.3** A transport or protocol failure is never retried automatically; the
OFBiz service may already have run. The caller is told to verify with a read.

## 4.2 — Approval (R-OTH-000)

**4.2.1** Every write SHALL carry `approval_required = true` and SHALL NOT be
executed without the approval the orchestrator collected.

**4.2.2** `create_service_config`, `create_entity_sync_config` and
`archive_record` additionally require human confirmation (`interrupt_on`).

**4.2.3** Read-only `performFind` through the `lookup` route is the only
operation that does not require approval.

## 4.3 — Reference integrity (R-OTH-001 / R-OTH-002)

**4.3.1** `uom.uom_type_id` MUST reference an existing `uom_type` row;
otherwise the tool raises `R-OTH-001` and writes nothing.

**4.3.2** `enumeration.enum_type_id` MUST reference an existing
`enumeration_type` row; otherwise the tool raises `R-OTH-002` and writes
nothing.

## 4.4 — Date windows (R-OTH-003)

**4.4.1** When both dates are present, `custom_time_period.from_date` and every
`uom_conversion_dated` window MUST satisfy `from_date < thru_date`.
Violation raises `R-OTH-003`.

**4.4.2** A missing `thru_date` is an open-ended window and is valid.

## 4.5 — Temporal expressions (R-OTH-004)

**4.5.1** A `temporal_expression` MUST resolve to at least one date. The tool
accepts `date1` / `date2` or a date-expression `string1`; with none of them it
raises `R-OTH-004` and writes nothing.

**4.5.2** When both dates are present they MUST satisfy R-OTH-003.

## 4.6 — Notes (R-OTH-005) and immutability (R-OTH-IMM)

**4.6.1** `note_data` is append-only. The agent exposes `create_note` only; it
has no update or delete tool, and a reply MUST report
`note_updated = false`, `note_deleted = false`.

**4.6.2** A record in an archived state (`*_ARCHIVED`, a closed
`custom_time_period`, or an `OTH_ARCHIVED::…` marker) SHALL be read-only except
via an explicit reversal. The tools enforce this before any write.

**4.6.3** Clause 8.1 never deletes a row: `row_deleted` is always `false`.

## 4.7 — Strictly read-only lookup

**4.7.1** The `lookup` subagent SHALL receive only `perform_find`. No
`create*`, `update*` or `delete*` service is exposed to it.

**4.7.2** A reply from the lookup route MUST report `mutated = false`.

**4.7.3** Cross-domain **writes** are refused: this agent writes only its own
reference tables. A write that touches another domain's table belongs to that
domain's agent.

## 4.8 — Table map

See `_shared/04-table-map.md` for the entity → mount → tool mapping.
