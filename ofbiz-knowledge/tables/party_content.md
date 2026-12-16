---
type: PostgreSQL Table
title: public.party_content
description: OFBiz party table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/party_content
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.party_content

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_id` | character varying(20) | no |  | PK |  |
| `content_id` | character varying(20) | no |  | PK |  |
| `party_content_type_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `content_id` references [content](/tables/content.md) (`content_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `party_content_type_id` references [party_content_type](/tables/party_content_type.md) (`party_content_type_id`)

# Examples

```sql
SELECT * FROM "public"."party_content" LIMIT 10;
```
