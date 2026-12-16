---
type: PostgreSQL Table
title: public.temporal_expression_assoc
description: OFBiz other table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/temporal_expression_assoc
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.temporal_expression_assoc

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `from_temp_expr_id` | character varying(20) | no |  | PK |  |
| `to_temp_expr_id` | character varying(20) | no |  | PK |  |
| `expr_assoc_type` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `from_temp_expr_id` references [temporal_expression](/tables/temporal_expression.md) (`temp_expr_id`)
* `to_temp_expr_id` references [temporal_expression](/tables/temporal_expression.md) (`temp_expr_id`)

# Examples

```sql
SELECT * FROM "public"."temporal_expression_assoc" LIMIT 10;
```
