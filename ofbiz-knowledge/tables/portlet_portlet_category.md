---
type: PostgreSQL Table
title: public.portlet_portlet_category
description: OFBiz other table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/portlet_portlet_category
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
row_estimate: 55
---

# public.portlet_portlet_category

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `portal_portlet_id` | character varying(20) | no |  | PK |  |
| `portlet_category_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `portlet_category_id` references [portlet_category](/tables/portlet_category.md) (`portlet_category_id`)
* `portal_portlet_id` references [portal_portlet](/tables/portal_portlet.md) (`portal_portlet_id`)

# Examples

```sql
SELECT * FROM "public"."portlet_portlet_category" LIMIT 10;
```
