---
type: PostgreSQL Table
title: public.gl_account_group_member
description: OFBiz accounting table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/gl_account_group_member
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.gl_account_group_member

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `gl_account_id` | character varying(20) | no |  | PK |  |
| `gl_account_group_type_id` | character varying(20) | no |  | PK |  |
| `gl_account_group_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `gl_account_id` references [gl_account](/tables/gl_account.md) (`gl_account_id`)
* `gl_account_group_id` references [gl_account_group](/tables/gl_account_group.md) (`gl_account_group_id`)
* `gl_account_group_type_id` references [gl_account_group_type](/tables/gl_account_group_type.md) (`gl_account_group_type_id`)

# Examples

```sql
SELECT * FROM "public"."gl_account_group_member" LIMIT 10;
```
