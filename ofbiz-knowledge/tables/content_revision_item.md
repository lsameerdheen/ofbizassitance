---
type: PostgreSQL Table
title: public.content_revision_item
description: OFBiz content table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/content_revision_item
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
---

# public.content_revision_item

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `content_id` | character varying(20) | no |  | PK |  |
| `content_revision_seq_id` | character varying(20) | no |  | PK |  |
| `item_content_id` | character varying(20) | no |  | PK |  |
| `old_data_resource_id` | character varying(20) | yes |  | FK |  |
| `new_data_resource_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `content_id, content_revision_seq_id` references [content_revision](/tables/content_revision.md) (`content_id, content_revision_seq_id`)
* `new_data_resource_id` references [data_resource](/tables/data_resource.md) (`data_resource_id`)
* `old_data_resource_id` references [data_resource](/tables/data_resource.md) (`data_resource_id`)

# Examples

```sql
SELECT * FROM "public"."content_revision_item" LIMIT 10;
```
