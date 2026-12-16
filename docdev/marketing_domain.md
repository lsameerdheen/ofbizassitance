# Marketing Agent — Generation Document

## Objective

Create the marketing domain agent under `agents/marketing/`, mirroring
`agents/orders/` and `agents/purchaseorder/`. Own container, same folder
structure and runtime shape.

## Reference

- `marketing.md` — **table catalogue only** (marketing campaigns, segments,
  contact lists, sales opportunities, tracking codes). No
  business-operations/rules section attached. Guard-rails must be derived and
  marked `TODO-REVIEW`.
- `agents/purchaseorder/` — reference implementation; this document is modelled
  on `purchase_order_domain.md`.

## Marketing operational skills

| Clause | Operation | Subagent |
|--------|-----------|----------|
| 5.1 | Create marketing campaign | `campaigns` |
| 5.2 | Manage campaign roles & prices | `campaigns` |
| 6.1 | Create / manage contact list & segment | `segments` |
| 6.2 | Manage subscriptions | `segments` |
| 7.1 | Track sales opportunity (stage / history) | `opportunities` |
| 7.2 | Manage tracking codes & visits | `opportunities` |
| 8.1 | Close campaign | orchestrator |
| 8.2 | Archive campaign | orchestrator |

## Architecture
ofbiz-agent-frontend
│ /auth /refresh /chat /healthz
▼
agents/marketing/server.py FastAPI, port 8096
│
▼
agents/marketing/agentworkflow.py LangGraph + LoadBalancedAgentPool
│
▼
agents/marketing/agent.py orchestrator (Deep Agent)
│ route ∈ {campaigns, segments, opportunities, router}
│ verify() → R-MKTG structural checks
▼
subagents/{campaigns,segments,opportunities}_agent.py
│
▼
tools/ofbiz_tools.py ──► ofbiz-mcp <base>/mcp/marketing ──► OFBiz ERP

text

### Context persistence

- **Short-term:** Redis checkpointer, thread key `user:<user_id>:marketing`.
- **Long-term:** Qdrant collection `ofbiz_marketing_memories`, digest projected
  to `./memory/<thread_id>.md`.
- Subagents compiled with the same `checkpointer`/`store`; compact packet
  `{goal, entities, skill_file, approval_required}`.

### Orchestration flow (per turn)

Same 7-step flow as P2P; `verify()` enforces the R-MKTG structural checks
listed under Guard-rails.

## Skills folder structure
agents/marketing/skills/
├── SKILL.md
├── README.md
├── MANIFEST.yaml
├── assets/
│ └── marketing-domain.md ← distilled from marketing.md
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
├── 05-campaigns/
│ ├── 05.1-campaign-create.md
│ └── 05.2-campaign-roles.md
│
├── 06-segments/
│ ├── 06.1-contact-list-segment.md
│ └── 06.2-subscription.md
│
├── 07-opportunities/
│ ├── 07.1-sales-opportunity.md
│ └── 07.2-tracking-code.md
│
└── 08-closure/
├── 08.1-campaign-close.md
└── 08.2-campaign-archive.md

text

Each clause file carries YAML frontmatter (`skill_id`, `clause`, `domain:
marketing`, `operation_group`, `operation_type`, `primary_tables`,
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
| `campaigns` | `skills/05-campaigns/05.1-campaign-create.md` |
| `segments` | `skills/06-segments/06.1-contact-list-segment.md` |
| `opportunities` | `skills/07-opportunities/07.1-sales-opportunity.md` |
| `router` | `skills/SKILL.md` |

`approval_required` is true for `create_campaign`, `create_contact_list`,
`create_segment_group`, `create_sales_opportunity`, `create_tracking_code`,
`close_campaign`, `archive_campaign`.

## Guard-rails (business rules)

**TODO-REVIEW** — no business rules are stated in `marketing.md`. Derive only
the following structural invariants and mark each `TODO-REVIEW`:

| Rule | Meaning | Source |
|------|---------|--------|
| R-MKTG-001 | `marketing_campaign.from_date < thru_date` when both set. | `TODO-REVIEW` |
| R-MKTG-002 | `contact_list_party` must reference an existing `party_id`. | `TODO-REVIEW` |
| R-MKTG-003 | `sales_opportunity` stage must be from `sales_opportunity_stage`. | `TODO-REVIEW` |
| R-MKTG-004 | `tracking_code` `from_date < thru_date` and unique per campaign. | `TODO-REVIEW` |
| R-MKTG-005 | `subscription` communication must be opt-in-respecting (no write without `subscription_comm_event` consent). | `TODO-REVIEW` (privacy) |
| R-MKTG-IMM | Campaigns in `MKTG_COMPLETED` / `MKTG_CANCELLED` are read-only except via reversal. | common |
| R-MKTG-000 | All writes require `approval_required=true`. | common |

Additional controls:

- Human confirmation (`interrupt_on` in `agent.py`) for `create_campaign`,
  `close_campaign`, `archive_campaign`, and any write that bulk-adds parties to
  a `contact_list`.
- Privacy: any write touching `subscription` or `contact_list_party` must
  record a `subscription_comm_event` (or equivalent consent) — enforced in
  tools, never trusted to the LLM.

## OFBiz services used

| Operation | Service(s) | MCP domain |
|-----------|-----------|------------|
| Campaign | `createMarketingCampaign`, `createMarketingCampaignRole`, `createMarketingCampaignPrice` | marketing |
| Segments | `createContactList`, `createContactListParty`, `createSegmentGroup`, `createSegmentGroupClassification` | marketing |
| Subscription | `createSubscription`, `createSubscriptionActivity`, `createSubscriptionCommEvent` | marketing |
| Opportunity | `createSalesOpportunity`, `createSalesOpportunityStage`, `createSalesOpportunityHistory` | marketing |
| Tracking | `createTrackingCode`, `createTrackingCodeOrder`, `createTrackingCodeVisit` | marketing |
| Lookup | `performFind` | common |

## Ports and environment

| Component | Default |
|-----------|---------|
| Marketing agent | **8096** (`PORT`) |
| OFBiz MCP server | 8000, mounts `/mcp/marketing` |
| Frontend dev | 5173 |

Required at import: `REDIS_URL`, `QDRANT_URL`, `MCP_BASE_URL`. Per-domain
`.env.example` also declares `AGENT_POOL_SIZE`.

## Deployment

```bash
docker build -f agents/marketing/Dockerfile_marketing -t ofbiz-marketing-agent .
docker run -p 8096:8096 --env-file agents/marketing/.env ofbiz-marketing-agent
Container runs python server.py, exposes :8096, health-checks /healthz.

Status / follow-ups
Input file is a table catalogue only. Before generating skill bodies,
author assets/marketing-domain.md from marketing.md + OFBiz service
definitions, and mark every invented rule TODO-REVIEW.

No test suite exists yet; mirror skills/testing/ofbiz-agents/ for unit
coverage of decide(), verify() and the R-MKTG tool guard-rails.

Frontend still points at the O2C agent; add a domain switch to target :8096.