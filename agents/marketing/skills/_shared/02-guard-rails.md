---
skill_id: ofbiz-marketing.shared.guard-rails
parent_spec: OFBiz-MARKETING-CS-1.0
clauses: [4.1, 4.2, 4.3, 4.4, 4.5, 4.6]
role: shared
status: normative
---

# Clause 4 — General Requirements (Guard-Rails)

> **TODO-REVIEW** — `marketing_domain.md` is a table catalogue and states no
> business rules. Every R-MKTG-001 … R-MKTG-005 rule in this file is **derived
> from OFBiz entity semantics** and MUST be signed off by a domain expert before
> it is treated as normative. The rule identifiers are stable; the semantics are
> provisional. R-MKTG-IMM and R-MKTG-000 are `common` rows: they restate the
> read-only and approval policy every domain agent uses.

## 4.1 — Service invocation

**4.1.1** Every state-changing skill SHALL be executed within a database
transaction (**[TX]**).

**4.1.2** Operations SHOULD be performed through OFBiz services
(`createMarketingCampaign`, `updateMarketingCampaign`,
`createMarketingCampaignRole`, `createMarketingCampaignPrice`,
`createMarketingCampaignPromo`, `createContactList`, `createContactListParty`,
`signUpForContactList`, `createSegmentGroup`,
`createSegmentGroupClassification`, `createSubscription`,
`createSubscriptionActivity`, `createSubscriptionCommEvent`,
`createSalesOpportunity`, `updateSalesOpportunity`,
`createSalesOpportunityStage`, `createTrackingCode`, `createTrackingCodeOrder`)
so that marketing and audit side-effects are triggered.

**4.1.3** Direct writes SHALL be reserved for cases where no service equivalent
exists (campaign close / archive through `updateMarketingCampaign`) and MUST use
the documented fields (`statusId`, `isActive`, `thruDate`).

**4.1.4** The agent SHALL NOT fabricate an identifier. Every `campaign_id`,
`contact_list_id`, `segment_group_id`, `party_id`, `subscription_id`,
`communication_event_id`, `sales_opportunity_id`, `opportunity_stage_id`,
`tracking_code_id`, `order_id`, `group_id`, `subgroup_id` used in a
state-changing call MUST come from the user, from memory, or from a prior read in
the same turn.

**4.1.5** All structural checks (date windows, party existence, stage existence,
tracking-code uniqueness, consent evidence) SHALL be computed by the tool layer,
never by the language model.

**4.1.6** There is no marketing delete for a campaign in this agent: a campaign
is retired with Clause 8.1 / 8.2 (close, then archive), never deleted.

**4.1.7** Every marketing write goes to `/mcp/marketing`; subscriptions, sales
opportunities and tracking-code orders go to `/mcp/order`; lookups go through
`/mcp/common` `performFind`. There is no combined marketing write mount.

## 4.2 — Campaign status (TODO-REVIEW)

The domain document defines **no** status machine. The agent accepts this status
catalogue derived from the `marketing_campaign.status_id` FK:

```
MKTG_PLANNED ──► MKTG_ACTIVE ──► close_campaign ──► MKTG_COMPLETED (+ is_active=N)
       │                              │
       └──► close_campaign ───────────┘
                                      └──► archive_campaign ──► is_active=N (terminal)
```

**4.2.1** The status SHALL be one of `MKTG_PLANNED`, `MKTG_ACTIVE`,
`MKTG_COMPLETED`, `MKTG_CANCELLED`. An unknown status SHALL be treated as
`MKTG_PLANNED`. The set is `TODO-REVIEW`.

**4.2.2** The status is read from `marketing_campaign.status_id`; there is no
derived marker. `is_active` (`Y`/`N`) is a separate flag.

**4.2.3** A status in `MKTG_TERMINAL_STATUSES` is terminal and read-only: a
campaign SHALL NOT move out of it except through the closure path (R-MKTG-IMM).
The terminal set defaults to `MKTG_COMPLETED,MKTG_CANCELLED` and is
`TODO-REVIEW`; `MKTG_TERMINAL_STATUSES` is the configuration key.

**4.2.4** `marketing_campaign` has **no** `ARCHIVED` status. An archived campaign
is a terminal campaign with `is_active = N` (Clause 8.2, `TODO-REVIEW`).

**4.2.5** A transition not expressible in the catalogue SHALL be rejected rather
than guessed.

## 4.3 — Closure markers (TODO-REVIEW)

**4.3.1** `close_campaign` SHALL set `status_id = MKTG_COMPLETED` and
`is_active = N` through `updateMarketingCampaign`.

**4.3.2** `archive_campaign` SHALL only act on a campaign that is already
terminal, and SHALL set `is_active = N`.

**4.3.3** A campaign SHALL only be archived when it is terminal first (or
`close_campaign` runs first).

**4.3.4** A closed / archived campaign is read-only: writes to it SHALL be
rejected except the closure path (R-MKTG-IMM).

## 4.4 — Business rules

| Clause | Rule | Source |
|--------|------|--------|
| **4.4.1 (R-MKTG-001)** | `marketing_campaign.from_date < thru_date` when both are set. | `TODO-REVIEW` |
| **4.4.2 (R-MKTG-002)** | `contact_list_party` MUST reference an existing `party_id`. | `TODO-REVIEW` |
| **4.4.3 (R-MKTG-003)** | `sales_opportunity` stage MUST be from `sales_opportunity_stage`. | `TODO-REVIEW` |
| **4.4.4 (R-MKTG-004)** | `tracking_code.from_date < thru_date` and the code is unique per campaign (and group / subgroup). | `TODO-REVIEW` |
| **4.4.5 (R-MKTG-005)** | `subscription` communication MUST be opt-in-respecting: no write without `subscription_comm_event` consent. | `TODO-REVIEW` (privacy) |
| **4.4.6 (R-MKTG-IMM)** | Campaigns in `MKTG_COMPLETED` / `MKTG_CANCELLED` are read-only except via the closure path. | `common` |
| **4.4.7 (R-MKTG-000)** | All writes require `approval_required=true`; the `interrupt_on` subset (`create_campaign`, `add_contact_list_party`, `close_campaign`, `archive_campaign`) also requires explicit human confirmation before execution. | `common` |

### Where each rule is enforced

| Rule | Tool enforcement | `verify()` enforcement |
|------|------------------|------------------------|
| R-MKTG-001 | `_validate_window()` in `create_campaign`, `update_campaign`, `add_campaign_role`, `add_campaign_price`, `add_campaign_promo` | `intent == "campaign"` date-window test |
| R-MKTG-002 | `_require_party()` in `add_campaign_role`, `add_contact_list_party`, `sign_up_contact_list`, `create_contact_list` (owner), `create_sales_opportunity` (account) | `contact_list_party.party_exists is False` → violation |
| R-MKTG-003 | `_require_stage()` in `create_sales_opportunity`, `update_sales_opportunity_stage` | `sales_opportunity` / `sales_opportunity_stage` with `stage_exists is False` → violation |
| R-MKTG-004 | `_validate_window()` + `_tracking_code_conflict()` in `create_tracking_code` | `tracking_code` date-window + `tracking_code_unique is False` → violation |
| R-MKTG-005 | `_contact_list_consent()` in `add_contact_list_party`; `_require_subscription_consent()` in `create_subscription`, `create_subscription_activity`, `record_subscription_comm_event`; `_record_subscription_comm_event()` records evidence | `subscription` / `subscription_activity` / `subscription_comm_event` / `contact_list_party` with `consent_recorded is not True` → violation |
| R-MKTG-IMM | `_require_mutable_campaign()` in every campaign-write tool; `close_campaign` / `archive_campaign` are the only paths that may touch a terminal campaign | `is_archived is True` on a mutating intent; terminal `status_id` with `is_closed is not True` → violation |
| R-MKTG-000 | every write tool returns `approval_required: true`; `decide()` sets it for every write | successful write intent with `approval_required is not True` → violation |

## 4.5 — Segregation of duties and approval (normative)

**4.5.1** Campaign creation (Clause 5.1) and campaign close (Clause 8.1) SHOULD
use different user logins.

**4.5.2** Contact-list membership (Clause 6.1) and consent recording
(`subscription_comm_event`) SHOULD be auditable to the same source event.

**4.5.3** Close (Clause 8.1) and archive (Clause 8.2) SHALL each require explicit
human confirmation (`interrupt_on`).

## 4.6 — Cross-domain and privacy controls

**4.6.1 (R-MKTG-005)** Any write touching `subscription` or `contact_list_party`
MUST record consent. `add_contact_list_party` refuses a party/list pair with no
recorded opt-in and redirects to the OFBiz opt-in flow
(`signUpForContactList`). `create_subscription` requires a valid
`communication_event_id` and writes a `subscription_comm_event`. The check is
performed in the tool layer and re-verified in `verify()`; it is never trusted to
the LLM. `TODO-REVIEW` (privacy).

**4.6.2** A `tracking_code_visit` that converts is recorded as a
`tracking_code_order`; an anonymous visit with no order cannot be written with
the generated tools. This limitation is recorded in the asset file and the
generation report.

**4.6.3** No cross-domain write. The marketing agent writes only marketing,
order-domain marketing services (subscriptions, opportunities, tracking-code
orders) and never a party, product, order or accounting record.
