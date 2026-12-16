---
type: OFBiz Domain (distilled)
title: OFBiz marketing domain — agent asset
description: table catalogue, service map and substitutions for the marketing agent
tags: [ofbiz, marketing, asset]
generated: {by: marketing-agent/0.1.0, at: '2026-12-13'}
---

# Marketing Domain Asset

Distilled from `ofbiz-knowledge/domains/marketing.md` (a table catalogue) and the
generated OFBiz service modules (`ofbiz-mcp/src/apiserver/ofbiz_mcp/tools/`).
**No business rules are stated by the source.** Every rule marked `TODO-REVIEW`
is derived from OFBiz entity semantics.

## Tables

### Campaigns

- `marketing_campaign` (23 cols) — PK `marketing_campaign_id`; FK
  `parent_campaign_id`, `status_id`, `currency_uom_id`. Holds `campaign_name`,
  `campaign_summary`, `budgeted_cost`, `actual_cost`, `estimated_cost`,
  `expected_response_percent`, `expected_revenue`, `num_sent`, `converted_leads`,
  `is_active`, `from_date`, `thru_date`, `start_date`, `created_by_user_login`,
  `last_modified_by_user_login`.
- `marketing_campaign_role` (9 cols) — PK (`marketing_campaign_id`, `party_id`,
  `role_type_id`, `from_date`); `thru_date`.
- `marketing_campaign_price` (8 cols) — PK (`marketing_campaign_id`,
  `product_price_rule_id`, `from_date`); `thru_date`.
- `marketing_campaign_promo` (8 cols) — PK (`marketing_campaign_id`,
  `product_promo_id`, `from_date`); `thru_date`.
- `marketing_campaign_note` (6 cols) — PK (`marketing_campaign_id`, `note_id`).

### Contact lists & segments

- `contact_list` (21 cols) — PK `contact_list_id`; FK `contact_list_type_id`,
  `marketing_campaign_id`, `owner_party_id`, `contact_mech_type_id`. Holds
  `contact_list_name`, `description`, `comments`, `is_public`, `single_use`,
  `opt_out_screen`, `verify_email_subject`.
- `contact_list_party` (10 cols) — PK (`contact_list_id`, `party_id`,
  `from_date`); `thru_date`, `status_id`, `preferred_contact_mech_id`,
  `base_location`.
- `contact_list_party_status` (11 cols) — party/list consent status history.
- `contact_list_comm_status` (11 cols) — communication status per list.
- `contact_list_type` (6 cols) — list type catalogue.
- `segment_group` (8 cols) — PK `segment_group_id`; FK `segment_group_type_id`,
  `product_store_id`; `description`.
- `segment_group_classification` (6 cols) — PK (`segment_group_id`,
  `party_classification_group_id`).
- `segment_group_geo` (6 cols), `segment_group_role` (7 cols),
  `segment_group_type` (6 cols).

### Sales opportunities

- `sales_opportunity` (18 cols) — PK `sales_opportunity_id`; FK
  `opportunity_stage_id`, `account_party_id`, `lead_party_id`,
  `marketing_campaign_id`, `currency_uom_id`, `type_enum_id`, `data_source_id`.
  Holds `opportunity_name`, `description`, `estimated_amount`,
  `estimated_probability`, `estimated_close_date`, `next_step`,
  `next_step_date`, `created_by_user_login`.
- `sales_opportunity_stage` (8 cols) — PK `opportunity_stage_id`;
  `description`, `default_probability`, `sequence_num`.
- `sales_opportunity_history` (16 cols) — stage-change history.
- `sales_opportunity_role` (7 cols), `sales_opportunity_competitor` (9 cols),
  `sales_opportunity_quote` (6 cols), `sales_opportunity_trck_code` (7 cols),
  `sales_opportunity_work_effort` (6 cols).

### Tracking codes

- `tracking_code` (23 cols) — PK `tracking_code_id`; FK `tracking_code_type_id`,
  `marketing_campaign_id`, `prod_catalog_id`. Holds `redirect_url`,
  `override_logo`, `override_css`, `comments`, `description`, `group_id`,
  `subgroup_id`, `from_date`, `thru_date`, `trackable_lifetime`,
  `billable_lifetime`.
- `tracking_code_order` (11 cols) — PK (`tracking_code_id`, `order_id`,
  `tracking_code_type_id`); `is_billable`, `site_id`,
  `affiliate_referred_time_stamp`.
- `tracking_code_visit` (8 cols) — visit rows.
- `tracking_code_order_return` (13 cols).
- `tracking_code_type` (6 cols) — code type catalogue.

### Subscriptions

- `subscription` (39 cols) — PK `subscription_id`; FK `party_id`,
  `subscription_type_id`, `communication_event_id`, `contact_mech_id`,
  `product_id`, `product_category_id`, `order_id`, `inventory_item_id`.
- `subscription_activity` (7 cols) — PK (`subscription_id`, `subscription_activity_seq_id`);
  `comments`, `date_sent`.
- `subscription_comm_event` (6 cols) — PK (`subscription_id`,
  `communication_event_id`); consent evidence for R-MKTG-005.
- `subscription_type` (8 cols), `subscription_attribute` (8 cols),
  `subscription_resource` (10 cols), `subscription_fulfillment_piece` (6 cols),
  `subscription_type_attr` (7 cols).

## Service map (generated MCP server)

| Operation | Service(s) | MCP mount |
|-----------|------------|-----------|
| Campaign | `createMarketingCampaign`, `updateMarketingCampaign`, `createMarketingCampaignRole`, `createMarketingCampaignPrice`, `createMarketingCampaignPromo`, `createMarketingCampaignNote` | `/mcp/marketing` |
| Segments | `createContactList`, `createContactListParty`, `updateContactListParty`, `signUpForContactList`, `unsubscribeContactListParty`, `createSegmentGroup`, `createSegmentGroupClassification` | `/mcp/marketing` |
| Subscription | `createSubscription`, `createSubscriptionActivity`, `createSubscriptionCommEvent` | `/mcp/order` |
| Opportunity | `createSalesOpportunity`, `updateSalesOpportunity`, `createSalesOpportunityStage` | `/mcp/order` |
| Tracking | `createTrackingCode`, `createTrackingCodeOrder` | `/mcp/marketing` / `/mcp/order` |
| Lookup | `performFind` | `/mcp/common` |

## Service substitutions

| Documented service | Generated reality | Substitution |
|--------------------|-------------------|--------------|
| `createSubscription` on marketing | lives in the `order` module | Call `/mcp/order` |
| `createSubscriptionActivity` on marketing | lives in the `order` module | Call `/mcp/order` |
| `createSubscriptionCommEvent` on marketing | lives in the `order` module | Call `/mcp/order` |
| `createSalesOpportunity` on marketing | lives in the `order` module | Call `/mcp/order` |
| `createSalesOpportunityStage` on marketing | lives in the `order` module | Call `/mcp/order` |
| `createSalesOpportunityHistory` | **not generated** | `updateSalesOpportunity` changes the stage; OFBiz records history |
| `createTrackingCodeOrder` on marketing | lives in the `order` module | Call `/mcp/order` |
| `createTrackingCodeVisit` | **not generated** | `createTrackingCodeOrder` records an order-attributed visit; anonymous visits without an order are not writable |
| `createSubscriptionActivity` link to subscription | generated wrapper exposes only `comments`, `dateSent`, `subscriptionActivityId` (no `subscriptionId`) | Consent is checked against the named subscription before the call, but the generated service cannot attach the activity row to it. `TODO-REVIEW` / gap |
| campaign close / archive service | **not generated** | `updateMarketingCampaign(statusId, isActive, thruDate)` |
| campaign `ARCHIVED` status | no such status in `marketing_campaign` | terminal status + `is_active=N` (TODO-REVIEW) |

## Invented rules (TODO-REVIEW)

| Rule | Statement | Derived from |
|------|-----------|--------------|
| R-MKTG-001 | `marketing_campaign.from_date < thru_date` | temporal column pair |
| R-MKTG-002 | `contact_list_party.party_id` must exist | FK to `party` |
| R-MKTG-003 | `sales_opportunity.opportunity_stage_id` must exist | FK to `sales_opportunity_stage` |
| R-MKTG-004 | `tracking_code.from_date < thru_date`, unique per campaign / group / subgroup | temporal pair + attribution key |
| R-MKTG-005 | subscription / contact-list writes need recorded consent | privacy requirement in the domain doc |
| R-MKTG-IMM | `MKTG_COMPLETED` / `MKTG_CANCELLED` are read-only except closure | common immutability policy |
| R-MKTG-000 | every write sets `approval_required=true` | common approval policy |
