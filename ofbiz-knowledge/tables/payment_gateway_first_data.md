---
type: PostgreSQL Table
title: public.payment_gateway_first_data
description: OFBiz accounting table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/payment_gateway_first_data
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.payment_gateway_first_data

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `payment_gateway_config_id` | character varying(20) | no |  | PK |  |
| `app_name` | character varying(255) | yes |  |  |  |
| `api_key` | character varying(255) | yes |  |  |  |
| `api_secret` | character varying(255) | yes |  |  |  |
| `transaction_url` | character varying(255) | yes |  |  |  |
| `enable_data_vault` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `payment_gateway_config_id` references [payment_gateway_config](/tables/payment_gateway_config.md) (`payment_gateway_config_id`)

# Examples

```sql
SELECT * FROM "public"."payment_gateway_first_data" LIMIT 10;
```
