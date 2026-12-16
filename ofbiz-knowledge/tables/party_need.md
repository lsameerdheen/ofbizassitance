---
type: PostgreSQL Table
title: public.party_need
description: OFBiz party table with 15 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/party_need
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.party_need

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_need_id` | character varying(20) | no |  | PK |  |
| `party_id` | character varying(20) | no |  | PK |  |
| `role_type_id` | character varying(20) | no |  | PK |  |
| `party_type_id` | character varying(20) | yes |  | FK |  |
| `need_type_id` | character varying(20) | yes |  | FK |  |
| `communication_event_id` | character varying(20) | yes |  | FK |  |
| `product_id` | character varying(20) | yes |  | FK |  |
| `product_category_id` | character varying(20) | yes |  | FK |  |
| `visit_id` | character varying(20) | yes |  |  |  |
| `datetime_recorded` | timestamp with time zone | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `communication_event_id` references [communication_event](/tables/communication_event.md) (`communication_event_id`)
* `need_type_id` references [need_type](/tables/need_type.md) (`need_type_id`)
* `product_category_id` references [product_category](/tables/product_category.md) (`product_category_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `party_type_id` references [party_type](/tables/party_type.md) (`party_type_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `role_type_id` references [role_type](/tables/role_type.md) (`role_type_id`)

# Examples

```sql
SELECT * FROM "public"."party_need" LIMIT 10;
```
