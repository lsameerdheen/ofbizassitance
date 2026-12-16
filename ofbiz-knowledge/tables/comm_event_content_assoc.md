---
type: PostgreSQL Table
title: public.comm_event_content_assoc
description: OFBiz other table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/comm_event_content_assoc
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.comm_event_content_assoc

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `content_id` | character varying(20) | no |  | PK |  |
| `communication_event_id` | character varying(20) | no |  | PK |  |
| `comm_content_assoc_type_id` | character varying(20) | yes |  | FK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `communication_event_id` references [communication_event](/tables/communication_event.md) (`communication_event_id`)
* `content_id` references [content](/tables/content.md) (`content_id`)
* `comm_content_assoc_type_id` references [comm_content_assoc_type](/tables/comm_content_assoc_type.md) (`comm_content_assoc_type_id`)

# Examples

```sql
SELECT * FROM "public"."comm_event_content_assoc" LIMIT 10;
```
