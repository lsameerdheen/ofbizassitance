# Other (Misc / Reference Data) Agent — Generation Document

## Objective

Create the "other" domain agent under `agents/other/`, mirroring
`agents/orders/` and `agents/purchaseorder/`. This domain covers the OFBiz
"everything else" bucket: service engine, entity sync, configuration, and any
table not covered by a specific domain. Own container, same folder structure
and runtime shape.

## Reference

- `other.md` — **table catalogue only** (service engine, entity sync,
  configuration, UOM, geo, enumeration, temporal expressions, notes,
  documents, etc.). No business-operations/rules section attached. Guard-rails
  must be derived and marked `TODO-REVIEW`.
- `agents/purchaseorder/` — reference implementation; this document is modelled
  on `purchase_order_domain.md`.

## Other operational skills

This domain is the OFBiz "everything else" bucket. Keep the subagent split
**minimal** and prefer read-only helpers.

| Clause | Operation | Subagent |
|--------|-----------|----------|
| 5.1 | Lookup reference data (UOM, geo, enumeration, status types) | `reference` |
| 5.2 | Manage custom time period & temporal expression | `reference` |
| 6.1 | Manage note / document / deliverable | `documents` |
| 6.2 | Manage service / job / entity-sync config | `documents` |
| 7.1 | Read-only cross-domain search (`performFind`) | `lookup` |
| 8.1 | Archive historical / other-domain records | orchestrator |

## Architecture
ofbiz-agent-frontend
│ /auth /refresh /chat /healthz
▼
agents/other/server.py FastAPI, port 8100
│
▼
agents/other/agentworkflow.py LangGraph + LoadBalancedAgentPool
│
▼
agents/other/agent.py orchestrator (Deep Agent)
│ route ∈ {reference, documents, lookup, router}
│ verify() → R-OTH structural checks
▼
subagents/{reference,documents,lookup}_agent.py
│
▼
tools/ofbiz_tools.py ──► ofbiz-mcp <base>/mcp/common ──► OFBiz ERP

text

### Context persistence

- **Short-term:** Redis checkpointer, thread key `user:<user_id>:other`.
- **Long-term:** Qdrant collection `ofbiz_other_memories`, digest projected to
  `./memory/<thread_id>.md`.
- Subagents compiled with the same `checkpointer`/`store`; compact packet
  `{goal, entities, skill_file, approval_required}`.

### Orchestration flow (per turn)

Same 7-step flow as P2P; `verify()` enforces the R-OTH structural checks listed
under Guard-rails.

## Skills folder structure
agents/other/skills/
├── SKILL.md
├── README.md
├── MANIFEST.yaml
├── assets/
│ └── other-domain.md ← distilled from other.md
│ (table catalogue only; guard-rails
│ TODO-REVIEW)
│
├── _shared/
│ ├── 00-overview.md
│ ├── 01-terms.md
│ ├── 02-guard-rails.md ← derived + TODO-REVIEW
│ ├── 03-formulas.md ← only if stated; else TODO-REVIEW
│ ├── 04-table-map.md
│ └── 05-compliance.md
│
├── 05-reference/
│ ├── 05.1-reference-lookup.md
│ └── 05.2-time-period.md
│
├── 06-documents/
│ ├── 06.1-note-document.md
│ └── 06.2-service-config.md
│
├── 07-lookup/
│ └── 07.1-perform-find.md
│
└── 08-closure/
└── 08.1-archive.md

text

Each clause file carries YAML frontmatter (`skill_id`, `clause`, `domain:
other`, `operation_group`, `operation_type`, `primary_tables`,
`applies_rules`, `formulas`, `requires`, `provides`, `signals`, `tags`) and a
body with Purpose / Preconditions / Procedure / Postconditions / Constraints /
Evidence.

## Routing policy

| Condition | Route |
|-----------|-------|
| `wants_human` or `policy_exception` | `escalate` (super, urgent) |
| required ID missing | `clarify` with that field |
| ambiguity ≥ 0.65 | `clarify` |
| domain confidence < 0.55 | `router` |
| otherwise | the identified subagent |

`_SKILL_FOR`:

| Route | Skill file |
|-------|-----------|
| `reference` | `skills/05-reference/05.1-reference-lookup.md` |
| `documents` | `skills/06-documents/06.1-note-document.md` |
| `lookup` | `skills/07-lookup/07.1-perform-find.md` |
| `router` | `skills/SKILL.md` |

`approval_required` is true for `create_note_data`, `create_document`,
`create_custom_time_period`, `create_temporal_expression`, `create_uom`,
`create_enumeration`, `archive_record`. Read-only `performFind` through the
`lookup` route does **not** require approval.

## Guard-rails (business rules)

**TODO-REVIEW** — no business rules are stated in `other.md`. Derive only the
following structural invariants and mark each `TODO-REVIEW`:

| Rule | Meaning | Source |
|------|---------|--------|
| R-OTH-001 | `uom.uom_type_id` must reference a valid `uom_type`. | `TODO-REVIEW` |
| R-OTH-002 | `enumeration.enum_type_id` must reference a valid `enumeration_type`. | `TODO-REVIEW` |
| R-OTH-003 | `custom_time_period.from_date < thru_date` when both set. | `TODO-REVIEW` |
| R-OTH-004 | `temporal_expression` must resolve to at least one date; else reject. | `TODO-REVIEW` |
| R-OTH-005 | `note_data` is append-only; never updated or deleted. | `TODO-REVIEW` |
| R-OTH-IMM | Records in `*_ARCHIVED` are read-only except via reversal. | common |
| R-OTH-000 | All writes require `approval_required=true` (except read-only `performFind`). | common |

Additional controls:

- **The `lookup` subagent is strictly read-only** — enforced in
  `tools/ofbiz_tools.py` (no `create*` / `update*` / `delete*` service is
  exposed to that subagent).
- Human confirmation (`interrupt_on` in `agent.py`) for `create_service_config`,
  `create_entity_sync_config`, `archive_record`.
- `other` may host **read-only cross-domain** `performFind` queries, but no
  cross-domain writes. Any write that touches a specific domain's table
  belongs to that domain's agent.

## OFBiz services used

| Operation | Service(s) | MCP domain |
|-----------|-----------|------------|
| Reference | `createUom`, `createUomConversion`, `createEnumeration`, `createStatusItem`, `createCustomTimePeriod`, `createTemporalExpression` | common |
| Documents | `createNoteData`, `createDocument`, `createDocumentAttribute`, `createDeliverable` | common |
| Lookup | `performFind` | common |

## Ports and environment

| Component | Default |
|-----------|---------|
| Other agent | **8100** (`PORT`) |
| OFBiz MCP server | 8000, mounts `/mcp/common` |
| Frontend dev | 5173 |

Required at import: `REDIS_URL`, `QDRANT_URL`, `MCP_BASE_URL`. Per-domain
`.env.example` also declares `AGENT_POOL_SIZE`.

## Deployment

```bash
docker build -f agents/other/Dockerfile_other -t ofbiz-other-agent .
docker run -p 8100:8100 --env-file agents/other/.env ofbiz-other-agent
Container runs python server.py, exposes :8100, health-checks /healthz.

Status / follow-ups
Input file is a table catalogue only. Before generating skill bodies,
author assets/other-domain.md from other.md + OFBiz service definitions,
and mark every invented rule TODO-REVIEW.

No test suite exists yet; mirror skills/testing/ofbiz-agents/ for unit
coverage of decide(), verify() and the R-OTH tool guard-rails.

Frontend still points at the O2C agent; add a domain switch to target :8100.