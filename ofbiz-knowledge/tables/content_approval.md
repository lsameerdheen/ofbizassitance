---
type: PostgreSQL Table
title: public.content_approval
description: OFBiz content table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/content_approval
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
---

# public.content_approval

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `content_approval_id` | character varying(20) | no |  | PK |  |
| `content_id` | character varying(20) | yes |  | FK |  |
| `content_revision_seq_id` | character varying(20) | yes |  |  |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `role_type_id` | character varying(20) | yes |  | FK |  |
| `approval_status_id` | character varying(20) | yes |  | FK |  |
| `approval_date` | timestamp with time zone | yes |  |  |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `approval_status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `content_id` references [content](/tables/content.md) (`content_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `role_type_id` references [role_type](/tables/role_type.md) (`role_type_id`)

# Examples

```sql
SELECT * FROM "public"."content_approval" LIMIT 10;
```
