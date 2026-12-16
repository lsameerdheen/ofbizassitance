---
type: PostgreSQL Table
title: public.test_field_type
description: OFBiz other table with 15 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/test_field_type
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.test_field_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `test_field_type_id` | character varying(20) | no |  | PK |  |
| `blob_field` | bytea | yes |  |  |  |
| `byte_array_field` | bytea | yes |  |  |  |
| `object_field` | bytea | yes |  |  |  |
| `date_field` | date | yes |  |  |  |
| `time_field` | time without time zone | yes |  |  |  |
| `date_time_field` | timestamp with time zone | yes |  |  |  |
| `fixed_point_field` | numeric(18,6) | yes |  |  |  |
| `floating_point_field` | double precision | yes |  |  |  |
| `numeric_field` | numeric(20,0) | yes |  |  |  |
| `clob_field` | text | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Examples

```sql
SELECT * FROM "public"."test_field_type" LIMIT 10;
```
