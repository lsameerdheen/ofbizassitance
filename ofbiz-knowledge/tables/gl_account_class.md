---
type: PostgreSQL Table
title: public.gl_account_class
description: OFBiz accounting table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/gl_account_class
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.gl_account_class

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `gl_account_class_id` | character varying(20) | no |  | PK |  |
| `parent_class_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `is_asset_class` | character(1) | yes |  |  |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_class_id` references [gl_account_class](/tables/gl_account_class.md) (`gl_account_class_id`)

# Referenced by

* [gl_account](/tables/gl_account.md) via `gl_account_class_id`
* [gl_account_class](/tables/gl_account_class.md) via `parent_class_id`

# Examples

```sql
SELECT * FROM "public"."gl_account_class" LIMIT 10;
```
