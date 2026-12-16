---
type: PostgreSQL Table
title: public.content_purpose_operation
description: OFBiz content table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/content_purpose_operation
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
row_estimate: 53
---

# public.content_purpose_operation

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `content_purpose_type_id` | character varying(20) | no |  | PK |  |
| `content_operation_id` | character varying(20) | no |  | PK |  |
| `role_type_id` | character varying(20) | no |  | PK |  |
| `status_id` | character varying(20) | no |  | PK |  |
| `privilege_enum_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `content_operation_id` references [content_operation](/tables/content_operation.md) (`content_operation_id`)
* `privilege_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `role_type_id` references [role_type](/tables/role_type.md) (`role_type_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `content_purpose_type_id` references [content_purpose_type](/tables/content_purpose_type.md) (`content_purpose_type_id`)

# Examples

```sql
SELECT * FROM "public"."content_purpose_operation" LIMIT 10;
```
