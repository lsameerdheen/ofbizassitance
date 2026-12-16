---
name: ofbiz-marketing-domain
skill_id: ofbiz-marketing.router
description: >
  OFBiz marketing domain skill set: marketing campaigns and campaign roles /
  prices / promos, contact lists and segment groups, subscriptions and their
  consent evidence, sales opportunities (stage / history), tracking codes
  (orders / visits), plus orchestrator-owned campaign close / archive. Includes
  the R-MKTG guard-rails (TODO-REVIEW) derived from OFBiz entity semantics.
---

# Marketing Domain Skills

## Overview

The Marketing domain manages how the ERP reaches, segments and converts its
audience: marketing campaigns and the roles, price rules and promotions attached
to them; contact lists and segment groups that group parties for outreach;
subscriptions and the communication events that record consent; sales
opportunities and their stages and history; and tracking codes, orders and
visits used to attribute response. The source document
(`docdev/marketing_domain.md` / `marketing.md`) is a **table catalogue only**: it
states no business rules, state machine or formulas, so every guard-rail below is
derived from OFBiz entity semantics and marked `TODO-REVIEW`.

### Ports

- **Port 8096** - Marketing agent (default)
- **Port 8000** - OFBiz MCP server, mounts `/mcp/marketing`, `/mcp/order` and
  `/mcp/common`

### Routes

| Route | Owns |
|-------|------|
| `campaigns` | marketing campaigns, campaign roles, prices, promotions |
| `segments` | contact lists, segment groups, subscriptions, consent |
| `opportunities` | sales opportunities, stages, tracking codes, orders, visits |
| `router` | cross-cutting policy / guard-rail reference |

### Approval Required Ops

`approval_required=true` for the seven listed operations, and for every write via
R-MKTG-000:

| # | Operation | Tool |
|---|-----------|------|
| 1 | create_campaign | `create_campaign` |
| 2 | create_contact_list | `create_contact_list` |
| 3 | create_segment_group | `create_segment_group` |
| 4 | create_sales_opportunity | `create_sales_opportunity` |
| 5 | create_tracking_code | `create_tracking_code` |
| 6 | close_campaign | `close_campaign` |
| 7 | archive_campaign | `archive_campaign` |

### Interrupt On Ops (`interrupt_on`)

| # | Tool | Reason |
|---|------|--------|
| 1 | `create_campaign` | opens a marketing campaign and commits budget |
| 2 | `add_contact_list_party` | bulk-adds parties to a contact list (privacy) |
| 3 | `close_campaign` | completes a campaign (terminal) |
| 4 | `archive_campaign` | retires a campaign's records (terminal) |

`create_contact_list`, `create_segment_group`, `create_sales_opportunity` and
`create_tracking_code` are approval-gated but not interrupt-gated: they create a
new record rather than complete or retire an existing one.

---

## Guard-Rails and Scope

All skills in this domain are subject to `_shared/02-guard-rails.md`. R-MKTG-001 …
R-MKTG-005 are **TODO-REVIEW** because the domain document states none; they are
derived only from OFBiz entity constraints. R-MKTG-IMM and R-MKTG-000 are
`common` rows.

| Rule | Meaning |
|------|---------|
| **R-MKTG-001** | `marketing_campaign.from_date` must be earlier than `thru_date` when both are set. |
| **R-MKTG-002** | `contact_list_party` must reference an existing `party_id`. |
| **R-MKTG-003** | A `sales_opportunity` stage must come from `sales_opportunity_stage`. |
| **R-MKTG-004** | `tracking_code.from_date` must be earlier than `thru_date`, and the code must be unique per campaign (group / subgroup). |
| **R-MKTG-005** | Subscription and contact-list communication must be opt-in respecting: no write without recorded `subscription_comm_event` consent (privacy). |
| **R-MKTG-IMM** | Campaigns in `MKTG_COMPLETED` / `MKTG_CANCELLED` are read-only except via the closure path. |
| **R-MKTG-000** | Every write requires `approval_required=true`; the `interrupt_on` subset also needs explicit human confirmation. |

---

## Subskills Structure

### Campaigns Clause: 05-campaigns/

- `05.1-campaign-create.md` - create a campaign and read it with its roles,
  prices and promos (R-MKTG-001, R-MKTG-000).
- `05.2-campaign-roles.md` - manage campaign roles, price rules and promotions
  (R-MKTG-002, R-MKTG-IMM).

### Segments Clause: 06-segments/

- `06.1-contact-list-segment.md` - contact lists, contact-list parties (with
  consent) and segment groups (R-MKTG-002, R-MKTG-005).
- `06.2-subscription.md` - subscriptions, activities and consent evidence
  (R-MKTG-005).

### Opportunities Clause: 07-opportunities/

- `07.1-sales-opportunity.md` - create a sales opportunity and move its stage
  (R-MKTG-003).
- `07.2-tracking-code.md` - tracking codes, order attribution and visits
  (R-MKTG-004).

### Closure Clause: 08-closure/ (orchestrator-owned)

- `08.1-campaign-close.md` - complete a campaign.
- `08.2-campaign-archive.md` - archive a terminal campaign.

---

## Service Substitutions

The domain document maps every service to the `marketing` MCP domain, but the
generated server splits them across `marketing`, `order` and `common`. Two
services are also absent from the generated tools. Each substitution is repeated
in the relevant clause and in `assets/marketing-domain.md`.

| Original assumption | Workaround | Notes |
|---------------------|------------|-------|
| all writes on `/mcp/marketing` | campaigns / lists / segments / tracking codes on `/mcp/marketing`; subscriptions, opportunities and tracking-code orders on `/mcp/order` | The generated `order` module owns those services (`createSubscription`, `createSalesOpportunity`, `createTrackingCodeOrder`, …) |
| `createSubscriptionCommEvent` | `createSubscriptionCommEvent` on `/mcp/order` | Present in the order module, not the marketing module |
| `createSalesOpportunityHistory` | `updateSalesOpportunity` (stage change); OFBiz records history itself | No generated history tool |
| `createTrackingCodeVisit` | `createTrackingCodeOrder` (order-attributed visit) | No generated visit tool; anonymous visits without an order cannot be written |
| campaign `ARCHIVED` status | terminal campaign (`MKTG_COMPLETED` / `MKTG_CANCELLED`) with `is_active=N` | `marketing_campaign` has no `ARCHIVED` status (TODO-REVIEW) |
| campaign close / archive service | `updateMarketingCampaign(statusId=..., isActive=N, thruDate=...)` | No close / archive service |

---

## State Machine

The domain document defines **no state machine**. The derived status catalogue
and its terminal set are `TODO-REVIEW` in `_shared/02-guard-rails.md` 4.2; the
agent accepts `MKTG_PLANNED`, `MKTG_ACTIVE`, `MKTG_COMPLETED` and `MKTG_CANCELLED`
and refuses to write to a campaign in a configured terminal status (R-MKTG-IMM).

```
MKTG_PLANNED ──► MKTG_ACTIVE ──► close_campaign ──► MKTG_COMPLETED (+ is_active=N)
       │                              │
       └──► close_campaign ───────────┘
                                      └──► archive_campaign ──► is_active=N (terminal)
```

---

## Formula Definitions

The domain document states **no formulas** (`_shared/03-formulas.md` is
`TODO-REVIEW`). The tool layer performs no scoring or forecasting computation.
The only derived values are structural: the status derivation (H-1), the
date-window test (H-2), the consent-evidence lookup (H-3) and the tracking-code
uniqueness test (H-4).

---

## Skill Dependencies

- **Shared subskills**: `_shared/00-overview` ... `_shared/05-compliance`
- **Tools**: `tools/ofbiz_tools.py` (campaign / segment / opportunity / closure
  groups)
- **Memory**: `memorycompress.py` for ID compression (campaign, contact list,
  segment group, opportunity, tracking code)

---

## Testing

No offline test suite has been created for this domain yet. The intended
location is `skills/testing/ofbiz-marketing/`; once it exists, run:

```powershell
py -3 -m pytest skills/testing/ofbiz-marketing -v
```

Only syntax validation was performed for this generation pass
(`py -3 -m py_compile`); see `agents/marketing/GENERATION_REPORT.md` §6.
