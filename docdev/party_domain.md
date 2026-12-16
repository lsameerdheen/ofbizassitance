# Party Agent — Generation Document

## Objective

Create the party domain agent under `agents/party/`, mirroring
`agents/orders/` and `agents/purchaseorder/`. Own container, same folder
structure and runtime shape.

## Reference

- `party.md` — **table catalogue only** (parties, people, organisations, roles,
  contact mechanisms, addresses, customers, suppliers). No
  business-operations/rules section attached. Guard-rails must be derived and
  marked `TODO-REVIEW`.
- `agents/purchaseorder/` — reference implementation; this document is modelled
  on `purchase_order_domain.md`.

## Party operational skills

| Clause | Operation | Subagent |
|--------|-----------|----------|
| 5.1 | Create party (person / organisation / group) | `party` |
| 5.2 | Manage party roles & classifications | `party` |
| 6.1 | Manage contact mechanisms (email / phone / address) | `contact` |
| 6.2 | Manage party relationships | `contact` |
| 7.1 | Vendor / supplier onboarding | `vendors` |
| 7.2 | Supplier rating & preference | `vendors` |
| 8.1 | Close / deactivate party | orchestrator |
| 8.2 | Archive party | orchestrator |

## Architecture
ofbiz-agent-frontend
│ /auth /refresh /chat /healthz
▼
agents/party/server.py FastAPI, port 8094
│
▼
agents/party/agentworkflow.py LangGraph + LoadBalancedAgentPool
│
▼
agents/party/agent.py orchestrator (Deep Agent)
│ route ∈ {party, contact, vendors, router}
│ verify() → R-PARTY structural checks
▼
subagents/{party,contact,vendors}_agent.py
│
▼
tools/ofbiz_tools.py ──► ofbiz-mcp <base>/mcp/party ──► OFBiz ERP

text

### Context persistence

- **Short-term:** Redis checkpointer, thread key `user:<user_id>:party`.
- **Long-term:** Qdrant collection `ofbiz_party_memories`, digest projected to
  `./memory/<thread_id>.md`.
- Subagents compiled with the same `checkpointer`/`store`; compact packet
  `{goal, entities, skill_file, approval_required}`.

### Orchestration flow (per turn)

Same 7-step flow as P2P; `verify()` enforces the R-PARTY structural checks
listed under Guard-rails.

## Skills folder structure
agents/party/skills/
├── SKILL.md
├── README.md
├── MANIFEST.yaml
├── assets/
│ └── party-domain.md ← distilled from party.md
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
├── 05-party/
│ ├── 05.1-party-create.md
│ └── 05.2-party-roles.md
│
├── 06-contact/
│ ├── 06.1-contact-mech.md
│ └── 06.2-party-relationship.md
│
├── 07-vendors/
│ ├── 07.1-vendor-onboard.md
│ └── 07.2-supplier-rating.md
│
└── 08-closure/
├── 08.1-party-deactivate.md
└── 08.2-party-archive.md

text

Each clause file carries YAML frontmatter (`skill_id`, `clause`, `domain:
party`, `operation_group`, `operation_type`, `primary_tables`, `applies_rules`,
`formulas`, `requires`, `provides`, `signals`, `tags`) and a body with Purpose /
Preconditions / Procedure / Postconditions / Constraints / Evidence.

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
| `party` | `skills/05-party/05.1-party-create.md` |
| `contact` | `skills/06-contact/06.1-contact-mech.md` |
| `vendors` | `skills/07-vendors/07.1-vendor-onboard.md` |
| `router` | `skills/SKILL.md` |

`approval_required` is true for `create_party`, `create_party_role`,
`create_contact_mech`, `create_party_relationship`, `onboard_vendor`,
`deactivate_party`, `archive_party`.

## Guard-rails (business rules)

**TODO-REVIEW** — no business rules are stated in `party.md`. Derive only the
following structural invariants and mark each `TODO-REVIEW`:

| Rule | Meaning | Source |
|------|---------|--------|
| R-PARTY-001 | A `party` must have exactly one of `person` or `party_group` (or be a `party_type` group). | `TODO-REVIEW` |
| R-PARTY-002 | A `party_role` (`SUPPLIER`, `BILL_FROM_VENDOR`, `CUSTOMER`, `BILL_TO_CUSTOMER`) must exist before the party can be used on an order/PO. | `TODO-REVIEW` (mirrors P2P R-P2P-009) |
| R-PARTY-003 | `party_relationship` must not create a cycle. | `TODO-REVIEW` |
| R-PARTY-004 | `postal_address` must have `country_geo_id` and `city`. | `TODO-REVIEW` |
| R-PARTY-005 | `party_identification` type must be from `party_identification_type`. | `TODO-REVIEW` |
| R-PARTY-IMM | `party_status` in terminal states (`PARTY_DISABLED`, `PARTY_ARCHIVED`) is read-only except via reversal. | common |
| R-PARTY-000 | All writes require `approval_required=true`. | common |

Additional controls:

- Human confirmation (`interrupt_on` in `agent.py`) for `deactivate_party`,
  `archive_party`, `onboard_vendor`.
- Segregation of duties: vendor onboarding and supplier-rating update SHOULD use
  different logins.

## OFBiz services used

| Operation | Service(s) | MCP domain |
|-----------|-----------|------------|
| Party | `createParty`, `createPerson`, `createPartyGroup`, `updateParty`, `createPartyStatus` | party |
| Roles | `addPartyRole`, `createPartyClassification` | party |
| Contact | `createContactMech`, `createPostalAddress`, `createTelecomNumber`, `createEmailAddress`, `createPartyContactMech` | party |
| Relationship | `createPartyRelationship`, `createPartyRelationshipType` | party |
| Vendor | `createSupplierProduct`, `createSupplierPrefOrder`, `createSupplierRatingType` | party / product |
| Lookup | `performFind` | common |

## Ports and environment

| Component | Default |
|-----------|---------|
| Party agent | **8094** (`PORT`) |
| OFBiz MCP server | 8000, mounts `/mcp/party` |
| Frontend dev | 5173 |

Required at import: `REDIS_URL`, `QDRANT_URL`, `MCP_BASE_URL`. Per-domain
`.env.example` also declares `AGENT_POOL_SIZE`.

## Deployment

```bash
docker build -f agents/party/Dockerfile_party -t ofbiz-party-agent .
docker run -p 8094:8094 --env-file agents/party/.env ofbiz-party-agent
Container runs python server.py, exposes :8094, health-checks /healthz.

Status / follow-ups
Input file is a table catalogue only. Before generating skill bodies,
author assets/party-domain.md from party.md + OFBiz service definitions,
and mark every invented rule TODO-REVIEW.

No test suite exists yet; mirror skills/testing/ofbiz-agents/ for unit
coverage of decide(), verify() and the R-PARTY tool guard-rails.

Frontend still points at the O2C agent; add a domain switch to target :8094.