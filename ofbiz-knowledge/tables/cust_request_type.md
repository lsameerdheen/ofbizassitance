---
type: PostgreSQL Table
title: public.cust_request_type
description: OFBiz other table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/cust_request_type
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.cust_request_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `cust_request_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `party_id` references [party](/tables/party.md) (`party_id`)
* `parent_type_id` references [cust_request_type](/tables/cust_request_type.md) (`cust_request_type_id`)

# Referenced by

* [cust_request](/tables/cust_request.md) via `cust_request_type_id`
* [cust_request_category](/tables/cust_request_category.md) via `cust_request_type_id`
* [cust_request_resolution](/tables/cust_request_resolution.md) via `cust_request_type_id`
* [cust_request_type](/tables/cust_request_type.md) via `parent_type_id`
* [cust_request_type_attr](/tables/cust_request_type_attr.md) via `cust_request_type_id`

# Examples

```sql
SELECT * FROM "public"."cust_request_type" LIMIT 10;
```
