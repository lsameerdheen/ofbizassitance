---
type: PostgreSQL Table
title: public.content_assoc
description: OFBiz content table with 19 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/content_assoc
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
row_estimate: 228
---

# public.content_assoc

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `content_id` | character varying(20) | no |  | PK |  |
| `content_id_to` | character varying(20) | no |  | PK |  |
| `content_assoc_type_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `content_assoc_predicate_id` | character varying(20) | yes |  | FK |  |
| `data_source_id` | character varying(20) | yes |  | FK |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `map_key` | character varying(100) | yes |  |  |  |
| `upper_coordinate` | numeric(20,0) | yes |  |  |  |
| `left_coordinate` | numeric(20,0) | yes |  |  |  |
| `created_date` | timestamp with time zone | yes |  |  |  |
| `created_by_user_login` | character varying(255) | yes |  | FK |  |
| `last_modified_date` | timestamp with time zone | yes |  |  |  |
| `last_modified_by_user_login` | character varying(255) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `created_by_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)
* `data_source_id` references [data_source](/tables/data_source.md) (`data_source_id`)
* `content_id` references [content](/tables/content.md) (`content_id`)
* `last_modified_by_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)
* `content_assoc_predicate_id` references [content_assoc_predicate](/tables/content_assoc_predicate.md) (`content_assoc_predicate_id`)
* `content_id_to` references [content](/tables/content.md) (`content_id`)
* `content_assoc_type_id` references [content_assoc_type](/tables/content_assoc_type.md) (`content_assoc_type_id`)

# Examples

```sql
SELECT * FROM "public"."content_assoc" LIMIT 10;
```
