---
type: PostgreSQL Table
title: public.affiliate
description: OFBiz party table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/affiliate
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.affiliate

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_id` | character varying(20) | no |  | PK |  |
| `affiliate_name` | character varying(100) | yes |  |  |  |
| `affiliate_description` | character varying(255) | yes |  |  |  |
| `year_established` | character varying(10) | yes |  |  |  |
| `site_type` | character varying(255) | yes |  |  |  |
| `site_page_views` | character varying(255) | yes |  |  |  |
| `site_visitors` | character varying(255) | yes |  |  |  |
| `date_time_created` | timestamp with time zone | yes |  |  |  |
| `date_time_approved` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `party_id` references [party](/tables/party.md) (`party_id`)
* `party_id` references [party_group](/tables/party_group.md) (`party_id`)

# Examples

```sql
SELECT * FROM "public"."affiliate" LIMIT 10;
```
