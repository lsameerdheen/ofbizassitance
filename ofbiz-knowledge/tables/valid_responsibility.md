---
type: PostgreSQL Table
title: public.valid_responsibility
description: OFBiz other table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/valid_responsibility
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.valid_responsibility

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `empl_position_type_id` | character varying(20) | no |  | PK |  |
| `responsibility_type_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `empl_position_type_id` references [empl_position_type](/tables/empl_position_type.md) (`empl_position_type_id`)
* `responsibility_type_id` references [responsibility_type](/tables/responsibility_type.md) (`responsibility_type_id`)

# Examples

```sql
SELECT * FROM "public"."valid_responsibility" LIMIT 10;
```
