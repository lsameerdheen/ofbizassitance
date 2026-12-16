---
type: PostgreSQL Table
title: public.requirement_cust_request
description: OFBiz order table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/requirement_cust_request
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.requirement_cust_request

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `cust_request_id` | character varying(20) | no |  | PK |  |
| `cust_request_item_seq_id` | character varying(20) | no |  | PK |  |
| `requirement_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `cust_request_id, cust_request_item_seq_id` references [cust_request_item](/tables/cust_request_item.md) (`cust_request_id, cust_request_item_seq_id`)
* `requirement_id` references [requirement](/tables/requirement.md) (`requirement_id`)

# Examples

```sql
SELECT * FROM "public"."requirement_cust_request" LIMIT 10;
```
