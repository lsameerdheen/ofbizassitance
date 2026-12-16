---
type: PostgreSQL Table
title: public.gl_xbrl_class
description: OFBiz accounting table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/gl_xbrl_class
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.gl_xbrl_class

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `gl_xbrl_class_id` | character varying(20) | no |  | PK |  |
| `parent_gl_xbrl_class_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_gl_xbrl_class_id` references [gl_xbrl_class](/tables/gl_xbrl_class.md) (`gl_xbrl_class_id`)

# Referenced by

* [gl_account](/tables/gl_account.md) via `gl_xbrl_class_id`
* [gl_xbrl_class](/tables/gl_xbrl_class.md) via `parent_gl_xbrl_class_id`

# Examples

```sql
SELECT * FROM "public"."gl_xbrl_class" LIMIT 10;
```
