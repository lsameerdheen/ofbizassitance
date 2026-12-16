---
type: PostgreSQL Table
title: public.empl_position_reporting_struct
description: OFBiz humanres table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/empl_position_reporting_struct
tags: [ofbiz, humanres]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: humanres
contains_pii: false
classified_by: rules
---

# public.empl_position_reporting_struct

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `empl_position_id_reporting_to` | character varying(20) | no |  | PK |  |
| `empl_position_id_managed_by` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `primary_flag` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `empl_position_id_managed_by` references [empl_position](/tables/empl_position.md) (`empl_position_id`)
* `empl_position_id_reporting_to` references [empl_position](/tables/empl_position.md) (`empl_position_id`)

# Examples

```sql
SELECT * FROM "public"."empl_position_reporting_struct" LIMIT 10;
```
