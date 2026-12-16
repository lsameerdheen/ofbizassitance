---
type: PostgreSQL Table
title: public.perf_review_item
description: OFBiz humanres table with 11 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/perf_review_item
tags: [ofbiz, humanres]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: humanres
contains_pii: false
classified_by: rules
---

# public.perf_review_item

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `employee_party_id` | character varying(20) | no |  | PK |  |
| `employee_role_type_id` | character varying(20) | no |  | PK |  |
| `perf_review_id` | character varying(20) | no |  | PK |  |
| `perf_review_item_seq_id` | character varying(20) | no |  | PK |  |
| `perf_review_item_type_id` | character varying(20) | yes |  |  |  |
| `perf_rating_type_id` | character varying(20) | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `employee_party_id, employee_role_type_id` references [party_role](/tables/party_role.md) (`party_id, role_type_id`)
* `employee_party_id` references [party](/tables/party.md) (`party_id`)
* `employee_party_id, employee_role_type_id, perf_review_id` references [perf_review](/tables/perf_review.md) (`employee_party_id, employee_role_type_id, perf_review_id`)

# Examples

```sql
SELECT * FROM "public"."perf_review_item" LIMIT 10;
```
