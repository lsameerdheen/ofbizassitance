# Marketing Domain Agent — Generation Report

Source document: `docdev/marketing_domain.md` (**table catalogue only** — no
business rules, state machine or formulas)
Reference table catalogue: `ofbiz-knowledge/domains/marketing.md`
Blueprint: `agents/product/` for the tree and closure pattern; `agents/orders/`
for the O2C runtime
Generated: 2026-12-13
Port: **8096**

---

## 1. Reconciliation note (Phase A)

| Doc requirement | Implementation | Match |
|-----------------|----------------|-------|
| Port 8096, `/auth` `/refresh` `/chat` `/healthz` | `server.py`, `config.py` (`PORT` default 8096) | ✅ |
| `LoadBalancedAgentPool` + LangGraph auth/chat machine | `agentworkflow.py` (`AGENT_POOL_SIZE`) | ✅ |
| Routes: campaigns, segments, opportunities, router | `systemonedecition.py` `_SKILL_FOR` | ✅ |
| 3 subagents + orchestrator-owned 8.1 / 8.2 | `agent.py` + `subagents/` + `CLOSURE_TOOLS` | ✅ |
| `decide()` / `verify()` separation | `systemonedecition.py` | ✅ |
| Skills tree with Clauses 5, 6, 7, 8 + shared 0–5 / compliance | `skills/` (see §2) | ✅ |
| Thread key `user:<user_id>:marketing` | `agentworkflow.py` | ✅ |
| Qdrant collection `ofbiz_marketing_memories` | `config.py`, `.env.example` | ✅ |
| `interrupt_on`: `create_campaign`, `add_contact_list_party`, `close_campaign`, `archive_campaign` | `agent.py` | ✅ |
| `approval_required`: `create_campaign`, `create_contact_list`, `create_segment_group`, `create_sales_opportunity`, `create_tracking_code`, `close_campaign`, `archive_campaign` | `systemonedecition.py` `_APPROVAL_ACTIONS` | ✅ |
| MCP mounts for marketing / subscription / opportunity / tracking writes | `tools/ofbiz_tools.py`, `config.py` (`/mcp/marketing`, `/mcp/order`, `/mcp/common`) | ✅ (split mount, see D-1) |
| Privacy / consent control | `_contact_list_consent`, `_require_subscription_consent`, `verify()` | ✅ (R-MKTG-005, TODO-REVIEW, see A-1) |
| `MKTG_TERMINAL_STATUSES` (R-MKTG-IMM) | `.env.example`, tools, `systemonedecition.py` | ✅ (TODO-REVIEW) |
| Guard-rails R-MKTG-001 … R-MKTG-005, R-MKTG-IMM, R-MKTG-000 | `skills/_shared/02-guard-rails.md`, tools, `verify()` | ✅ (all TODO-REVIEW except IMM/000) |
| No invented state machine | campaign status catalogue + closure markers | ✅ (TODO-REVIEW) |
| Frontend switch to `:8096` | `ofbiz-agent-frontend/src/ofbiz_agent_chat.tsx` | ✅ |

### TODO-REVIEW list

The source document is a table catalogue only. Every `R-MKTG-*` rule is derived
from OFBiz entity semantics and marked `TODO-REVIEW` in
`skills/_shared/02-guard-rails.md`:

- **R-MKTG-001** — `marketing_campaign.from_date` must be earlier than
  `thru_date` when both are set.
- **R-MKTG-002** — `contact_list_party` must reference an existing `party_id`.
- **R-MKTG-003** — a `sales_opportunity` stage must come from
  `sales_opportunity_stage`.
- **R-MKTG-004** — `tracking_code.from_date` must precede `thru_date`, and the
  code is unique per campaign (and group / subgroup).
- **R-MKTG-005** — subscription and contact-list writes need recorded opt-in
  consent (`subscription_comm_event` or an accepted
  `contact_list_party_status`). Privacy.
- **R-MKTG-IMM** — a campaign in `MKTG_COMPLETED` / `MKTG_CANCELLED` is
  read-only except the closure path (common).
- **R-MKTG-000** — every write requires `approval_required=true`; the
  `interrupt_on` subset also needs explicit human confirmation (common).

No formula is stated by the document; only structural helpers (H-1 … H-4) are
defined in `skills/_shared/03-formulas.md`.

### Phase A decisions

| Ref | Decision |
|-----|----------|
| **A-1** | R-MKTG-005 (consent) is enforced in the tool layer, never trusted to the LLM. `add_contact_list_party` refuses a party/list pair with no recorded opt-in and redirects to `sign_up_contact_list` (`signUpForContactList`); `create_subscription` requires a valid `communication_event_id` and writes a `subscription_comm_event`; `verify()` independently rejects a successful privacy-sensitive reply without `consent_recorded: true`. `TODO-REVIEW` (privacy). |
| **A-2** | `createSalesOpportunityHistory` is not generated. Stage changes are written with `updateSalesOpportunity`; OFBiz records the history row itself. Documented substitution. |
| **A-3** | `createTrackingCodeVisit` is not generated. A converting visit is written with `createTrackingCodeOrder` and requires an `order_id`; an anonymous visit with no order cannot be recorded. Documented gap. |
| **A-4** | `marketing_campaign` has no `ARCHIVED` status. Archive is a terminal campaign (`MKTG_COMPLETED` / `MKTG_CANCELLED`) with `is_active = N`. `TODO-REVIEW`. |
| **A-5** | No campaign close / archive service exists. Both use `updateMarketingCampaign(statusId, isActive, thruDate)`. `TODO-REVIEW`. |
| **A-6** | The domain document maps every service to the marketing module, but the generated server splits them: subscriptions, sales opportunities and tracking-code orders live on `/mcp/order`. Recorded in `skills/assets/marketing-domain.md`. |
| **A-7** | The document states no formulas, so the agent invents none. Response rates, revenue forecasts and opportunity probabilities are stored as supplied. |

---

## 2. Files generated

```
agents/marketing/
├── .env.example                        PORT=8096, MKTG_* guard-rail keys
├── Dockerfile_marketing                python server.py, EXPOSE 8096, /healthz check
├── README.md
├── GENERATION_REPORT.md                ← this file
├── config.py
├── server.py
├── agentworkflow.py
├── agent_builder.py
├── memorycompress.py                   campaign / list / segment / opportunity / code IDs
├── systemoneconnect.py
├── systemonedecition.py                decide() / verify() / closure_plan()
├── marketingskills.py                  MarketingSkillMiddleware
├── agent.py                            orchestrator + closure gate/tools
├── subagents/
│   ├── __init__.py
│   ├── _factory.py                     SUPER/SIMPLE models + skill middleware
│   ├── _common.py                      per-subagent prompts + JSON contract
│   ├── campaigns_agent.py
│   ├── segments_agent.py
│   └── opportunities_agent.py
├── tools/
│   ├── __init__.py
│   └── ofbiz_tools.py                  campaigns / segments / opportunities / closure tools
└── skills/
    ├── SKILL.md, README.md, MANIFEST.yaml
    ├── assets/marketing-domain.md
    ├── _shared/00-overview … 05-compliance
    ├── 05-campaigns/05.1-campaign-create.md, 05.2-campaign-roles.md
    ├── 06-segments/06.1-contact-list-segment.md, 06.2-subscription.md
    ├── 07-opportunities/07.1-sales-opportunity.md, 07.2-tracking-code.md
    └── 08-closure/08.1-campaign-close.md, 08.2-campaign-archive.md
```

Files outside `agents/marketing/`: the frontend domain switch (§7).
`agents/orders/` and `agents/purchaseorder/` are untouched.

---

## 3. Service verification

The generated FastMCP server mounts one app per real OFBiz module
(`ofbiz-mcp/src/apiserver/server.py`); the marketing services are **split**
across three mounts and there is no `/mcp/marketing`-only write path.

### `/mcp/marketing`

Verified against `ofbiz-mcp/src/apiserver/ofbiz_mcp/tools/marketing.py`:
`createMarketingCampaign`, `updateMarketingCampaign`,
`createMarketingCampaignRole`, `createMarketingCampaignPrice`,
`createMarketingCampaignPromo`, `createContactList`,
`createContactListParty`, `signUpForContactList`, `createSegmentGroup`,
`createSegmentGroupClassification`, `createTrackingCode`.

### `/mcp/order`

Verified against `ofbiz-mcp/src/apiserver/ofbiz_mcp/tools/order.py`:
`createSubscription`, `createSubscriptionActivity`,
`createSubscriptionCommEvent`, `createSalesOpportunity`,
`updateSalesOpportunity`, `createSalesOpportunityStage`,
`createTrackingCodeOrder`.

### `/mcp/common`

`performFind` reads (`_find_rows`), used for every existence check
(campaign, party, contact list, segment group, opportunity, stage, tracking code,
subscription consent).

### Service substitutions (documented in `skills/assets/marketing-domain.md`)

| Documented | Finding | Resolution |
|------------|---------|------------|
| all writes on `/mcp/marketing` | The generated server splits marketing vs order-domain services | Campaigns / lists / segments / tracking codes on `/mcp/marketing`; subscriptions, opportunities, tracking-code orders on `/mcp/order` |
| `createSubscription` on marketing | Exposed on `/mcp/order` | Call `/mcp/order` |
| `createSubscriptionActivity` on marketing | Exposed on `/mcp/order` | Call `/mcp/order` |
| `createSubscriptionCommEvent` on marketing | Exposed on `/mcp/order` | Call `/mcp/order` |
| `createSalesOpportunity` on marketing | Exposed on `/mcp/order` | Call `/mcp/order` |
| `createSalesOpportunityStage` on marketing | Exposed on `/mcp/order` | Call `/mcp/order` |
| `createSalesOpportunityHistory` | Not generated | `updateSalesOpportunity(opportunityStageId)`; OFBiz records history (A-2) |
| `createTrackingCodeOrder` on marketing | Exposed on `/mcp/order` | Call `/mcp/order` |
| `createTrackingCodeVisit` | Not generated | `createTrackingCodeOrder` with a required `order_id` (A-3) |
| `createSubscriptionActivity` link | Generated wrapper exposes only `comments`, `dateSent`, `subscriptionActivityId` (no `subscriptionId`) | Consent is still checked against the named subscription, but the activity row cannot be attached to it (documented gap) |
| campaign close / archive service | Not generated | `updateMarketingCampaign(statusId, isActive, thruDate)` (A-5) |
| campaign `ARCHIVED` status | No such status in `marketing_campaign` | terminal status + `is_active = N` (A-4) |

---

## 4. Deviations from the blueprint / doc

| # | Deviation | Reason |
|---|-----------|--------|
| D-1 | Marketing writes are split across `/mcp/marketing` and `/mcp/order`. | The generated `order` module owns subscriptions, sales opportunities and tracking-code orders; the marketing module does not expose them. |
| D-2 | `createSalesOpportunityHistory` is not called; stage changes use `updateSalesOpportunity`. | No generated history tool; OFBiz maintains the history row (A-2). |
| D-3 | `record_tracking_code_visit` requires an `order_id`. | No generated `createTrackingCodeVisit`; the tool records a `tracking_code_order` (A-3). |
| D-3b | `create_subscription_activity` cannot attach the activity row to a subscription. | The generated `createSubscriptionActivity` wrapper exposes no `subscriptionId`; the tool still gates on the subscribed party's recorded consent and flags the substitution in the reply. |
| D-4 | `MKTG_TERMINAL_STATUSES` is a configuration key (`MKTG_COMPLETED,MKTG_CANCELLED`) and archive is `is_active=N`. | `marketing_campaign` has no `ARCHIVED` status. TODO-REVIEW (A-4). |
| D-5 | `close_campaign` / `archive_campaign` are orchestrator-owned and approval-gated by `closure_plan` → `_closure_gate` → explicit confirmation. | The doc assigns closure to the orchestrator; no subagent owns closure tools. |
| D-6 | R-MKTG-005 consent is enforced structurally in the tool layer, not by instruction. Direct list adds without recorded consent are refused and redirected to `sign_up_contact_list`. | Privacy must not depend on the LLM (A-1). |
| D-7 | `approval_required` is set for **every** write (R-MKTG-000) in addition to the seven listed operations. | R-MKTG-000 is a `common` row: "every write requires approval_required=true". |
| D-8 | `verify()` is a **structural** reply verifier over R-MKTG-001 … R-MKTG-005 and Clauses 8.1 / 8.2; the hard guard-rails live in the tool layer. | Matches the product / orders pattern — the tool owns the database row. Compare `.upper()` so a lowercase `"success"` reply status still triggers the checks. |
| D-9 | `tools/ofbiz_tools.py` does **not** connect to MCP at import; each tool opens a short-lived `fastmcp.Client`. | Avoids blocking import and keeps the module importable in tests. |
| D-10 | `memorycompress.py` is rebranded to campaign / contact-list / segment-group / opportunity / tracking-code IDs (`MKTG`, `CL`, `SG`, `OPP`, `TC`). | The blueprint's product and P2P prefixes do not occur in this domain. |
| D-11 | `get_campaign`, `get_segment` and `get_opportunity` are read-only tools added beyond the verb list. | The doc lists `performFind` for lookups; these wrap the common reads and keep the subagents from inventing IDs. |

---

## 5. Guard-rail coverage

| Rule | Enforced in tools | Enforced in `verify()` |
|------|-------------------|------------------------|
| R-MKTG-001 campaign window | `_validate_window` in `create_campaign`, `update_campaign`, `add_campaign_role`, `add_campaign_price`, `add_campaign_promo` | `intent == "campaign"` date-window test |
| R-MKTG-002 party exists | `_require_party` in `add_campaign_role`, `add_contact_list_party`, `sign_up_contact_list`, `create_contact_list` (owner), `create_sales_opportunity` (account) | `contact_list_party.party_exists is False` → violation |
| R-MKTG-003 stage exists | `_require_stage` in `create_sales_opportunity`, `update_sales_opportunity_stage` | `sales_opportunity` / `sales_opportunity_stage` with `stage_exists is False` → violation |
| R-MKTG-004 tracking window + uniqueness | `_validate_window` + `_tracking_code_conflict` in `create_tracking_code` | `tracking_code` date-window + `tracking_code_unique is False` → violation |
| R-MKTG-005 consent | `_contact_list_consent` in `add_contact_list_party`; `_require_subscription_consent` in `create_subscription`, `create_subscription_activity`, `record_subscription_comm_event`; `_record_subscription_comm_event` records evidence | `subscription` / `subscription_activity` / `subscription_comm_event` / `contact_list_party` with `consent_recorded is not True` → violation |
| R-MKTG-IMM terminal campaign is read-only | `_require_mutable_campaign` on every campaign write; `close_campaign` / `archive_campaign` are the only paths that may touch a terminal campaign | `is_archived is True` on a mutating intent; terminal `status_id` with `is_closed is not True` → violation |
| R-MKTG-000 approval | every write returns `approval_required: true`; `decide()` sets it for every write | successful write intent with `approval_required is not True` → violation |
| Clause 8.1 close | `close_campaign` (`MKTG_COMPLETED`, `is_active=N`, idempotent) | `campaign_close` with `is_closed is False` → violation |
| Clause 8.2 archive | `archive_campaign` (terminal precondition, `is_active=N`, idempotent) | `campaign_archive` with `is_archived is False` → violation |

---

## 6. Test result

Per the generation run instruction, tests were **not executed**. Validation this
pass is syntax-only:

```
py -3 -m py_compile agents/marketing/*.py agents/marketing/subagents/*.py agents/marketing/tools/*.py
```

Result: see §6.1. No `pytest` suite for marketing was created or run; the
`skills/testing/ofbiz-marketing/` path referenced in `skills/SKILL.md` is a
forward-looking location, not a committed suite.

### 6.1 Syntax validation

```
COMPILE OK
```

Every Python module under `agents/marketing/` (including `subagents/` and
`tools/`) compiles with `py -3 -m py_compile`. Import-time behaviour is
intentionally not exercised: `config.py` requires `REDIS_URL`, `QDRANT_URL` and
`MCP_BASE_URL`, and `server.py` calls `_startup()` at import (mirrors
`agents/product/server.py`).

---

## 7. Frontend switch

Location: `ofbiz-agent-frontend/src/ofbiz_agent_chat.tsx`. Added
`marketing: { label: 'Marketing', port: 8096 }` to `AGENT_DOMAINS` and
`QUICK_PROMPTS_BY_DOMAIN.marketing` (**Create Campaign**, **Build Contact List**,
**New Opportunity**, **Close Campaign**). `config.test.js` was extended to assert
the new entry, the `:8096` URLs and the prompts.

**Pre-existing gap (not introduced here):** the checked-in
`ofbiz_agent_chat.tsx` is a domain-registry stub. It does not export
`DEFAULT_CONFIG`, `urlsForDomain`, `quickPromptsFor`, `ACCOUNTING_QUICK_PROMPTS`
or `MOCK_BOT_RESPONSES`, which `config.test.js` imports, and `App.jsx` expects a
default component export. The full UI currently exists only in
`dist/assets/index-*.js`. The marketing entry follows the same pattern as the
earlier `product` / `party` entries; restoring the full component is a separate
frontend task.

---

## 8. Open items

1. Create and run an offline suite for `decide()`, `verify()`, the skills tree,
   the tool groups and the memory digest (no Redis/Qdrant/MCP/LLM needed), then
   record pass/skip counts here.
2. Set up the gated live DeepEval run (`RUN_AGENT_EVALS=1`) once the full stack
   is up.
3. Confirm the `MKTG_TERMINAL_STATUSES` set and the R-MKTG-001 … R-MKTG-005
   semantics with the marketing / privacy owners (all `TODO-REVIEW`).
4. Confirm the default catalogue values (`MKTG_DEFAULT_CONTACT_LIST_TYPE`,
   `MKTG_DEFAULT_SEGMENT_GROUP_TYPE`, `MKTG_DEFAULT_OPPORTUNITY_STAGE`,
   `MKTG_DEFAULT_TRACKING_CODE_TYPE`, `MKTG_DEFAULT_CURRENCY`) with OFBiz ops.
5. Confirm the archive substitution (terminal status + `is_active=N`) and the
   close / archive service substitution (A-4, A-5).
6. `agentworkflow.py` still builds its auth/health bridge client from
   `MCP_SERVER_URL` (default `http://localhost:8000/mcp`) and calls legacy
   `ofbizserver_*` tools. The marketing tools do not use it, but the bridge must
   be repointed at the per-domain mounts or removed before an end-to-end run.
7. The `router` route dispatches `task("router", …)` but no `router` subagent is
   registered (mirrors `agents/product`). Until a router subagent exists, a
   low-confidence route should be answered from `skills/SKILL.md` rather than
   delegated.
8. Revisit the `/mcp/marketing` + `/mcp/order` split if the generated MCP server
   later exposes a unified marketing module or `createTrackingCodeVisit` /
   `createSalesOpportunityHistory`.
