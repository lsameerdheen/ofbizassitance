# OFBiz Marketing Domain Agent

Sibling of `agents/orders` (O2C), `agents/purchaseorder` (P2P),
`agents/party` and `agents/product`. Same runtime shape — FastAPI surface,
load-balanced worker pool, Redis short-term checkpointer, Qdrant long-term store,
Deep Agents subagents, and an OFBiz MCP tool layer — but scoped to the
**marketing** domain: campaigns and their roles / prices / promotions, contact
lists and segment groups, subscriptions and consent evidence, sales
opportunities and tracking codes.

```
ofbiz-agent-frontend ─► agents/marketing (FastAPI + LangGraph/Deep Agents)
                              │
                              ├─ tools/ofbiz_tools.py ─► ofbiz-mcp ─► OFBiz ERP
                              └─ skills/ (marketing clause specification)
```

## Lifecycle covered

| Clause | Operation | Subagent |
|--------|-----------|----------|
| 5.1 / 5.2 | Create / update a campaign, attach roles, price rules & promotions | `campaigns` |
| 6.1 / 6.2 | Contact lists, contact-list parties (with consent), segment groups, subscriptions | `segments` |
| 7.1 / 7.2 | Sales opportunities (stage / history), tracking codes (orders / visits) | `opportunities` |
| 8.1 / 8.2 | Close a campaign, archive a terminal campaign | orchestrator |

The source (`docdev/marketing_domain.md`) is a **table catalogue only**: it states
no business rules, state machine or formulas. Every `R-MKTG-*` rule is derived
from OFBiz entity semantics and marked `TODO-REVIEW` until a domain expert signs
it off. R-MKTG-IMM and R-MKTG-000 are `common` policy rows.

## Layout

```
agents/marketing/
├── server.py                # FastAPI: /auth /refresh /chat /healthz
├── agentworkflow.py         # auth/chat LangGraph + load-balanced agent pool
├── agent.py                 # orchestrator: route → subagent packet → verify
├── config.py                # env-driven settings
├── systemoneconnect.py      # Jev client
├── systemonedecition.py     # marketing routing policy, RouteDecision, verify()
├── memorycompress.py        # digest compression + memory tiers
├── marketingskills.py       # MarketingSkillMiddleware (skill loader)
├── agent_builder.py         # Redis checkpointer + Qdrant store
├── subagents/               # campaigns, segments, opportunities
├── tools/ofbiz_tools.py     # marketing tool groups over the OFBiz MCP server
├── skills/                  # marketing clause specification
│   ├── SKILL.md
│   ├── README.md
│   ├── MANIFEST.yaml
│   ├── assets/marketing-domain.md
│   ├── _shared/             # 00-overview … 05-compliance
│   ├── 05-campaigns/
│   ├── 06-segments/
│   ├── 07-opportunities/
│   └── 08-closure/
├── Dockerfile_marketing
└── .env.example
```

## Running

```powershell
# from agents/marketing
py -3 server.py                 # PORT defaults to 8096
```

The OFBiz MCP server must be reachable; set `MCP_BASE_URL`
(default `http://localhost:8000`, tools are mounted at `/mcp/<domain>`).
Set `REDIS_URL`, `QDRANT_URL` and `MCP_BASE_URL` — `config.py` raises at import
without them.

## Ports

| Component | Default |
|-----------|---------|
| This agent | **8096** (`PORT`) |
| O2C agent | 8089 |
| Party agent | 8094 |
| Product agent | 8095 |
| OFBiz MCP server | 8000 (`/mcp/marketing`, `/mcp/order`, `/mcp/common`) |
| Frontend dev | 5173 |

Always set `MCP_BASE_URL` explicitly end-to-end. Marketing writes are split
across two mounts:

- **`/mcp/marketing`** — `createMarketingCampaign`, `updateMarketingCampaign`,
  `createMarketingCampaignRole`, `createMarketingCampaignPrice`,
  `createMarketingCampaignPromo`, `createContactList`,
  `createContactListParty`, `signUpForContactList`, `createSegmentGroup`,
  `createSegmentGroupClassification`, `createTrackingCode`.
- **`/mcp/order`** — `createSubscription`, `createSubscriptionActivity`,
  `createSubscriptionCommEvent`, `createSalesOpportunity`,
  `updateSalesOpportunity`, `createSalesOpportunityStage`,
  `createTrackingCodeOrder`.
- **`/mcp/common`** — `performFind` reads.

The generated server has no `/mcp/subscription` or `/mcp/opportunity` mount, so
those order-domain services are called on `/mcp/order`.

Two documented services are **not generated** (see
`skills/assets/marketing-domain.md`):

- `createSalesOpportunityHistory` → a stage change is written with
  `updateSalesOpportunity`; OFBiz records the history row itself.
- `createTrackingCodeVisit` → a converting visit is written with
  `createTrackingCodeOrder` and therefore requires an `order_id`; an anonymous
  visit with no order cannot be recorded with the generated tools.

## API

| Route | Purpose |
|-------|---------|
| `POST /auth` | Exchange the OFBiz basic token for access/refresh tokens |
| `POST /refresh` | Refresh an expired access token |
| `POST /chat` | Run one marketing turn through the orchestrator pool |
| `GET /healthz` | Liveness probe |

`/chat` body: `{ "user_id": "...", "message": "...", "session_id": null }`
with `ofbiztoken` / `refreshtoken` headers. Thread key is
`user:<user_id>:marketing`; the Qdrant collection is
`ofbiz_marketing_memories`.

## Guard-rails (R-MKTG)

See `skills/_shared/02-guard-rails.md`. Summary (all `TODO-REVIEW` except
R-MKTG-IMM / R-MKTG-000):

| Rule | Meaning |
|------|---------|
| R-MKTG-001 | `marketing_campaign.from_date` must be earlier than `thru_date` when both are set |
| R-MKTG-002 | `contact_list_party` must reference an existing `party_id` |
| R-MKTG-003 | A `sales_opportunity` stage must come from `sales_opportunity_stage` |
| R-MKTG-004 | `tracking_code.from_date` must precede `thru_date`; the code is unique per campaign (and group / subgroup) |
| R-MKTG-005 | Subscription / contact-list writes need recorded opt-in consent (`subscription_comm_event` or an accepted `contact_list_party_status`) |
| R-MKTG-IMM | Campaigns in `MKTG_COMPLETED` / `MKTG_CANCELLED` are read-only except the closure path |
| R-MKTG-000 | Every write requires `approval_required=true`; the `interrupt_on` subset also needs explicit human confirmation |

Privacy (R-MKTG-005) is enforced in the tool layer, never trusted to the LLM:
`add_contact_list_party` refuses a party/list pair with no recorded opt-in and
redirects to `sign_up_contact_list` (`signUpForContactList`); `create_subscription`
requires a valid `communication_event_id` and writes a `subscription_comm_event`.
`verify()` independently rejects a successful privacy-sensitive reply that does
not carry `consent_recorded: true`.

## Human approval

`agent.py` sets `interrupt_on` for `create_campaign`, `add_contact_list_party`
(bulk contact-list add), `close_campaign` and `archive_campaign`.
`approval_required` is true for the seven listed operations —
`create_campaign`, `create_contact_list`, `create_segment_group`,
`create_sales_opportunity`, `create_tracking_code`, `close_campaign`,
`archive_campaign` — and for every write via R-MKTG-000. Clauses 8.1 / 8.2 are
orchestrator-owned: `_closure_gate` asks for the campaign ID and explicit
confirmation before `close_campaign` / `archive_campaign` run.

## Tests

No offline test suite for the marketing domain has been created yet; see
`GENERATION_REPORT.md` §6. Validation for the generation pass was syntax-only:

```powershell
py -3 -m py_compile agents/marketing/*.py agents/marketing/subagents/*.py agents/marketing/tools/*.py
```

## Docker

```powershell
# from the repository root
docker build -f agents/marketing/Dockerfile_marketing -t ofbiz-marketing-agent .
docker run -p 8096:8096 --env-file agents/marketing/.env ofbiz-marketing-agent
```
