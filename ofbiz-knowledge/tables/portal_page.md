---
type: PostgreSQL Table
title: public.portal_page
description: OFBiz other table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/portal_page
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.portal_page

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `portal_page_id` | character varying(20) | no |  | PK |  |
| `portal_page_name` | character varying(100) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `owner_user_login_id` | character varying(255) | yes |  |  |  |
| `original_portal_page_id` | character varying(20) | yes |  |  |  |
| `parent_portal_page_id` | character varying(20) | yes |  | FK |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `security_group_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `help_content_id` | character varying(20) | yes |  | FK |  |

# Relationships

* `parent_portal_page_id` references [portal_page](/tables/portal_page.md) (`portal_page_id`)
* `security_group_id` references [security_group](/tables/security_group.md) (`group_id`)
* `help_content_id` references [content](/tables/content.md) (`content_id`)

# Referenced by

* [portal_page](/tables/portal_page.md) via `parent_portal_page_id`
* [portal_page_column](/tables/portal_page_column.md) via `portal_page_id`
* [portal_page_portlet](/tables/portal_page_portlet.md) via `portal_page_id`

# Examples

```sql
SELECT * FROM "public"."portal_page" LIMIT 10;
```
