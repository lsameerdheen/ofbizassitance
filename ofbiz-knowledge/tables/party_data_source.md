---
type: PostgreSQL Table
title: public.party_data_source
description: OFBiz party table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/party_data_source
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.party_data_source

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_id` | character varying(20) | no |  | PK |  |
| `data_source_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `visit_id` | character varying(20) | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `is_create` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `data_source_id` references [data_source](/tables/data_source.md) (`data_source_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)

# Examples

```sql
SELECT * FROM "public"."party_data_source" LIMIT 10;
```
