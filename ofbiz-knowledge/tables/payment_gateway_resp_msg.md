---
type: PostgreSQL Table
title: public.payment_gateway_resp_msg
description: OFBiz accounting table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/payment_gateway_resp_msg
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.payment_gateway_resp_msg

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `payment_gateway_resp_msg_id` | character varying(20) | no |  | PK |  |
| `payment_gateway_response_id` | character varying(20) | yes |  | FK |  |
| `pgr_message` | text | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `payment_gateway_response_id` references [payment_gateway_response](/tables/payment_gateway_response.md) (`payment_gateway_response_id`)

# Examples

```sql
SELECT * FROM "public"."payment_gateway_resp_msg" LIMIT 10;
```
