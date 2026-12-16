---
type: PostgreSQL Table
title: public.party_rate_new
description: OFBiz party table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/party_rate_new
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.party_rate_new

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_id` | character varying(20) | no |  | PK |  |
| `rate_type_id` | character varying(20) | no |  | PK |  |
| `default_rate` | character(1) | yes |  |  |  |
| `percentage_used` | double precision | yes |  |  |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `party_id` references [party](/tables/party.md) (`party_id`)
* `rate_type_id` references [rate_type](/tables/rate_type.md) (`rate_type_id`)

# Examples

```sql
SELECT * FROM "public"."party_rate_new" LIMIT 10;
```
