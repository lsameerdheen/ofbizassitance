---
type: PostgreSQL Table
title: public.content_purpose
description: OFBiz content table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/content_purpose
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
---

# public.content_purpose

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `content_id` | character varying(20) | no |  | PK |  |
| `content_purpose_type_id` | character varying(20) | no |  | PK |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `content_id` references [content](/tables/content.md) (`content_id`)
* `content_purpose_type_id` references [content_purpose_type](/tables/content_purpose_type.md) (`content_purpose_type_id`)

# Examples

```sql
SELECT * FROM "public"."content_purpose" LIMIT 10;
```
