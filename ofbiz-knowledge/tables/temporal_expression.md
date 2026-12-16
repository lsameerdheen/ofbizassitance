---
type: PostgreSQL Table
title: public.temporal_expression
description: OFBiz other table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/temporal_expression
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
row_estimate: 139
---

# public.temporal_expression

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `temp_expr_id` | character varying(20) | no |  | PK |  |
| `temp_expr_type_id` | character varying(20) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `date1` | timestamp with time zone | yes |  |  |  |
| `date2` | timestamp with time zone | yes |  |  |  |
| `integer1` | numeric(20,0) | yes |  |  |  |
| `integer2` | numeric(20,0) | yes |  |  |  |
| `string1` | character varying(20) | yes |  |  |  |
| `string2` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [job_sandbox](/tables/job_sandbox.md) via `temp_expr_id`
* [temporal_expression_assoc](/tables/temporal_expression_assoc.md) via `from_temp_expr_id`
* [temporal_expression_assoc](/tables/temporal_expression_assoc.md) via `to_temp_expr_id`
* [work_effort](/tables/work_effort.md) via `temp_expr_id`

# Examples

```sql
SELECT * FROM "public"."temporal_expression" LIMIT 10;
```
