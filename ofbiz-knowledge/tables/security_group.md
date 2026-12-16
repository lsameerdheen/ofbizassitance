---
type: PostgreSQL Table
title: public.security_group
description: OFBiz security table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/security_group
tags: [ofbiz, security]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: security
contains_pii: false
classified_by: rules
---

# public.security_group

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `group_id` | character varying(20) | no |  | PK |  |
| `group_name` | character varying(255) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [party_relationship](/tables/party_relationship.md) via `security_group_id`
* [portal_page](/tables/portal_page.md) via `security_group_id`
* [protected_view](/tables/protected_view.md) via `group_id`
* [security_group_permission](/tables/security_group_permission.md) via `group_id`
* [user_login_security_group](/tables/user_login_security_group.md) via `group_id`

# Examples

```sql
SELECT * FROM "public"."security_group" LIMIT 10;
```
