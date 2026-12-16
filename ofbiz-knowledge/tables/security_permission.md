---
type: PostgreSQL Table
title: public.security_permission
description: OFBiz security table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/security_permission
tags: [ofbiz, security]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: security
contains_pii: false
classified_by: rules
row_estimate: 305
---

# public.security_permission

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `permission_id` | character varying(60) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Examples

```sql
SELECT * FROM "public"."security_permission" LIMIT 10;
```
