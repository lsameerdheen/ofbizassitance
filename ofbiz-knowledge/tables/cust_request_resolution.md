---
type: PostgreSQL Table
title: public.cust_request_resolution
description: OFBiz other table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/cust_request_resolution
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.cust_request_resolution

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `cust_request_resolution_id` | character varying(20) | no |  | PK |  |
| `cust_request_type_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `cust_request_type_id` references [cust_request_type](/tables/cust_request_type.md) (`cust_request_type_id`)

# Referenced by

* [cust_request_item](/tables/cust_request_item.md) via `cust_request_resolution_id`

# Examples

```sql
SELECT * FROM "public"."cust_request_resolution" LIMIT 10;
```
