---
type: PostgreSQL Table
title: public.empl_position_responsibility
description: OFBiz humanres table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/empl_position_responsibility
tags: [ofbiz, humanres]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: humanres
contains_pii: false
classified_by: rules
---

# public.empl_position_responsibility

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `empl_position_id` | character varying(20) | no |  | PK |  |
| `responsibility_type_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `empl_position_id` references [empl_position](/tables/empl_position.md) (`empl_position_id`)
* `responsibility_type_id` references [responsibility_type](/tables/responsibility_type.md) (`responsibility_type_id`)

# Examples

```sql
SELECT * FROM "public"."empl_position_responsibility" LIMIT 10;
```
