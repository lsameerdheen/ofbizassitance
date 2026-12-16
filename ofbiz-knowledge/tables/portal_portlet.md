---
type: PostgreSQL Table
title: public.portal_portlet
description: OFBiz other table with 14 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/portal_portlet
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
row_estimate: 53
---

# public.portal_portlet

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `portal_portlet_id` | character varying(20) | no |  | PK |  |
| `portlet_name` | character varying(100) | yes |  |  |  |
| `screen_name` | character varying(255) | yes |  |  |  |
| `screen_location` | character varying(255) | yes |  |  |  |
| `edit_form_name` | character varying(255) | yes |  |  |  |
| `edit_form_location` | character varying(255) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `screenshot` | character varying(2000) | yes |  |  |  |
| `security_service_name` | character varying(255) | yes |  |  |  |
| `security_main_action` | character varying(60) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [portal_page_portlet](/tables/portal_page_portlet.md) via `portal_portlet_id`
* [portlet_attribute](/tables/portlet_attribute.md) via `portal_portlet_id`
* [portlet_portlet_category](/tables/portlet_portlet_category.md) via `portal_portlet_id`

# Examples

```sql
SELECT * FROM "public"."portal_portlet" LIMIT 10;
```
