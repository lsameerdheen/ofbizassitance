---
type: PostgreSQL Table
title: public.party_qual
description: OFBiz party table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/party_qual
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.party_qual

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_id` | character varying(20) | no |  | PK |  |
| `party_qual_type_id` | character varying(20) | no |  | PK |  |
| `qualification_desc` | character varying(60) | yes |  |  |  |
| `title` | character varying(60) | yes |  |  |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `verif_status_id` | character varying(20) | yes |  | FK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `party_qual_type_id` references [party_qual_type](/tables/party_qual_type.md) (`party_qual_type_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `verif_status_id` references [status_item](/tables/status_item.md) (`status_id`)

# Examples

```sql
SELECT * FROM "public"."party_qual" LIMIT 10;
```
