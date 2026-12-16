---
type: PostgreSQL Table
title: public.gl_account_group_type
description: OFBiz accounting table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/gl_account_group_type
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.gl_account_group_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `gl_account_group_type_id` | character varying(20) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [gl_account_group](/tables/gl_account_group.md) via `gl_account_group_type_id`
* [gl_account_group_member](/tables/gl_account_group_member.md) via `gl_account_group_type_id`

# Examples

```sql
SELECT * FROM "public"."gl_account_group_type" LIMIT 10;
```
