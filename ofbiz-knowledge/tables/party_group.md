---
type: PostgreSQL Table
title: public.party_group
description: OFBiz party table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/party_group
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
row_estimate: 76
---

# public.party_group

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_id` | character varying(20) | no |  | PK |  |
| `group_name` | character varying(100) | yes |  |  |  |
| `group_name_local` | character varying(100) | yes |  |  |  |
| `office_site_name` | character varying(100) | yes |  |  |  |
| `annual_revenue` | numeric(18,2) | yes |  |  |  |
| `num_employees` | numeric(20,0) | yes |  |  |  |
| `ticker_symbol` | character varying(10) | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `logo_image_url` | character varying(2000) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `party_id` references [party](/tables/party.md) (`party_id`)

# Referenced by

* [affiliate](/tables/affiliate.md) via `party_id`
* [party_invitation_group_assoc](/tables/party_invitation_group_assoc.md) via `party_id_to`

# Examples

```sql
SELECT * FROM "public"."party_group" LIMIT 10;
```
