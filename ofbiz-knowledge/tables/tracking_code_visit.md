---
type: PostgreSQL Table
title: public.tracking_code_visit
description: OFBiz marketing table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/tracking_code_visit
tags: [ofbiz, marketing]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: marketing
contains_pii: false
classified_by: rules
---

# public.tracking_code_visit

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `tracking_code_id` | character varying(20) | no |  | PK |  |
| `visit_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `source_enum_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `source_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `tracking_code_id` references [tracking_code](/tables/tracking_code.md) (`tracking_code_id`)

# Examples

```sql
SELECT * FROM "public"."tracking_code_visit" LIMIT 10;
```
