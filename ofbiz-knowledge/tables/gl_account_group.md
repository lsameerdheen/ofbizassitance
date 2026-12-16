---
type: PostgreSQL Table
title: public.gl_account_group
description: OFBiz accounting table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/gl_account_group
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
row_estimate: 155
---

# public.gl_account_group

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `gl_account_group_id` | character varying(20) | no |  | PK |  |
| `gl_account_group_type_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `gl_account_group_type_id` references [gl_account_group_type](/tables/gl_account_group_type.md) (`gl_account_group_type_id`)

# Referenced by

* [gl_account_group_member](/tables/gl_account_group_member.md) via `gl_account_group_id`

# Examples

```sql
SELECT * FROM "public"."gl_account_group" LIMIT 10;
```
