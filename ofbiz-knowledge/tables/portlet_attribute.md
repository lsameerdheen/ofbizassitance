---
type: PostgreSQL Table
title: public.portlet_attribute
description: OFBiz other table with 11 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/portlet_attribute
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.portlet_attribute

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `portal_page_id` | character varying(20) | no |  | PK |  |
| `portal_portlet_id` | character varying(20) | no |  | PK |  |
| `portlet_seq_id` | character varying(20) | no |  | PK |  |
| `attr_name` | character varying(60) | no |  | PK |  |
| `attr_value` | character varying(255) | yes |  |  |  |
| `attr_description` | character varying(255) | yes |  |  |  |
| `attr_type` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `portal_portlet_id` references [portal_portlet](/tables/portal_portlet.md) (`portal_portlet_id`)

# Examples

```sql
SELECT * FROM "public"."portlet_attribute" LIMIT 10;
```
