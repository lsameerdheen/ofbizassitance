---
type: PostgreSQL Table
title: public.security_group_permission
description: OFBiz security table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/security_group_permission
tags: [ofbiz, security]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: security
contains_pii: false
classified_by: rules
row_estimate: 660
---

# public.security_group_permission

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `group_id` | character varying(20) | no |  | PK |  |
| `permission_id` | character varying(60) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `group_id` references [security_group](/tables/security_group.md) (`group_id`)

# Examples

```sql
SELECT * FROM "public"."security_group_permission" LIMIT 10;
```
