---
type: PostgreSQL Table
title: public.party_resume
description: OFBiz humanres table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/party_resume
tags: [ofbiz, humanres]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: humanres
contains_pii: false
classified_by: rules
---

# public.party_resume

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `resume_id` | character varying(20) | no |  | PK |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `content_id` | character varying(20) | yes |  |  |  |
| `resume_date` | timestamp with time zone | yes |  |  |  |
| `resume_text` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `party_id` references [party](/tables/party.md) (`party_id`)

# Examples

```sql
SELECT * FROM "public"."party_resume" LIMIT 10;
```
