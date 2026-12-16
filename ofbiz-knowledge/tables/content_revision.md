---
type: PostgreSQL Table
title: public.content_revision
description: OFBiz content table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/content_revision
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
---

# public.content_revision

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `content_id` | character varying(20) | no |  | PK |  |
| `content_revision_seq_id` | character varying(20) | no |  | PK |  |
| `committed_by_party_id` | character varying(20) | yes |  | FK |  |
| `comments` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `committed_by_party_id` references [party](/tables/party.md) (`party_id`)
* `content_id` references [content](/tables/content.md) (`content_id`)

# Referenced by

* [content_revision_item](/tables/content_revision_item.md) via `content_id, content_revision_seq_id`

# Examples

```sql
SELECT * FROM "public"."content_revision" LIMIT 10;
```
