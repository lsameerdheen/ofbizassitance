---
type: PostgreSQL Table
title: public.marketing_campaign_note
description: OFBiz marketing table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/marketing_campaign_note
tags: [ofbiz, marketing]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: marketing
contains_pii: false
classified_by: rules
---

# public.marketing_campaign_note

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `marketing_campaign_id` | character varying(20) | no |  | PK |  |
| `note_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `marketing_campaign_id` references [marketing_campaign](/tables/marketing_campaign.md) (`marketing_campaign_id`)
* `note_id` references [note_data](/tables/note_data.md) (`note_id`)

# Examples

```sql
SELECT * FROM "public"."marketing_campaign_note" LIMIT 10;
```
