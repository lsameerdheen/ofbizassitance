---
skill_id: ofbiz-marketing.shared.table-map
parent_spec: OFBiz-MARKETING-CS-1.0
clauses: [5, 6, 7, 8]
role: shared
status: normative
---

# Clause 5–8 — Table Map

## 5 — Campaigns

| Table | Key | Used by |
|-------|-----|---------|
| `marketing_campaign` | `marketing_campaign_id` | 05.1 create / update / read, 08.1 close, 08.2 archive |
| `marketing_campaign_role` | (`marketing_campaign_id`, `party_id`, `role_type_id`, `from_date`) | 05.2 roles |
| `marketing_campaign_price` | (`marketing_campaign_id`, `product_price_rule_id`, `from_date`) | 05.2 prices |
| `marketing_campaign_promo` | (`marketing_campaign_id`, `product_promo_id`, `from_date`) | 05.2 promos |
| `marketing_campaign_note` | (`marketing_campaign_id`, `note_id`) | optional notes |

## 6 — Segments & subscriptions

| Table | Key | Used by |
|-------|-----|---------|
| `contact_list` | `contact_list_id` | 06.1 create / read |
| `contact_list_party` | (`contact_list_id`, `party_id`, `from_date`) | 06.1 add party (consented) |
| `contact_list_party_status` | (`contact_list_id`, `party_id`, `from_date`, …) | 06.1 consent evidence |
| `contact_list_type` | `contact_list_type_id` | 06.1 list typing |
| `segment_group` | `segment_group_id` | 06.1 create / read |
| `segment_group_classification` | (`segment_group_id`, `party_classification_group_id`) | 06.1 classification |
| `segment_group_type` | `segment_group_type_id` | 06.1 group typing |
| `subscription` | `subscription_id` | 06.2 create / read |
| `subscription_activity` | (`subscription_id`, `subscription_activity_seq_id`) | 06.2 activity |
| `subscription_comm_event` | (`subscription_id`, `communication_event_id`) | 06.2 consent evidence (R-MKTG-005) |
| `subscription_type` | `subscription_type_id` | 06.2 typing |

## 7 — Opportunities & tracking

| Table | Key | Used by |
|-------|-----|---------|
| `sales_opportunity` | `sales_opportunity_id` | 07.1 create / stage / read |
| `sales_opportunity_stage` | `opportunity_stage_id` | 07.1 stage catalogue (R-MKTG-003) |
| `sales_opportunity_history` | (`sales_opportunity_id`, `opportunity_stage_id`, …) | 07.1 history (written by OFBiz) |
| `sales_opportunity_role` | (`sales_opportunity_id`, `party_id`, `role_type_id`) | 07.1 read |
| `sales_opportunity_trck_code` | (`sales_opportunity_id`, `tracking_code_id`) | 07.1 read |
| `tracking_code` | `tracking_code_id` | 07.2 create / read (R-MKTG-004) |
| `tracking_code_type` | `tracking_code_type_id` | 07.2 typing |
| `tracking_code_order` | (`tracking_code_id`, `order_id`, `tracking_code_type_id`) | 07.2 order attribution |
| `tracking_code_visit` | (`tracking_code_id`, `visit_id`) | 07.2 visits (no generated create service) |

## 8 — Closure

| Table | Key | Used by |
|-------|-----|---------|
| `marketing_campaign` | `marketing_campaign_id` | 08.1 close (`statusId=MKTG_COMPLETED`, `isActive=N`), 08.2 archive (`isActive=N`) |

## Cross-domain reads

`party`, `product_price_rule`, `product_promo`, `order`, `communication_event`
and `party_classification_group` are read only, through `/mcp/common`
`performFind`. The marketing agent never writes them.
