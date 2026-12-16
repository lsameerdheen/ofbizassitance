---
type: PostgreSQL Table
title: public.gift_card_fulfillment
description: OFBiz accounting table with 18 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/gift_card_fulfillment
tags: [ofbiz, accounting, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: true
classified_by: rules
---

# public.gift_card_fulfillment

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `fulfillment_id` | character varying(20) | no |  | PK |  |
| `type_enum_id` | character varying(20) | yes |  | FK |  |
| `merchant_id` | character varying(255) | yes |  |  |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `order_id` | character varying(20) | yes |  | FK |  |
| `order_item_seq_id` | character varying(20) | yes |  | FK |  |
| `survey_response_id` | character varying(20) | yes |  | FK |  |
| `card_number` | character varying(255) | yes |  |  |  |
| `pin_number` | character varying(255) | yes |  |  |  |
| `amount` | numeric(18,2) | yes |  |  |  |
| `response_code` | character varying(60) | yes |  |  |  |
| `reference_num` | character varying(60) | yes |  |  |  |
| `auth_code` | character varying(60) | yes |  |  |  |
| `fulfillment_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `type_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `order_id` references [order_header](/tables/order_header.md) (`order_id`)
* `order_id, order_item_seq_id` references [order_item](/tables/order_item.md) (`order_id, order_item_seq_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `survey_response_id` references [survey_response](/tables/survey_response.md) (`survey_response_id`)

# Examples

```sql
SELECT * FROM "public"."gift_card_fulfillment" LIMIT 10;
```
