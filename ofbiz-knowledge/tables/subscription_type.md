---
type: PostgreSQL Table
title: public.subscription_type
description: OFBiz marketing table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/subscription_type
tags: [ofbiz, marketing]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: marketing
contains_pii: false
classified_by: rules
---

# public.subscription_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `subscription_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [subscription_type](/tables/subscription_type.md) (`subscription_type_id`)

# Referenced by

* [subscription](/tables/subscription.md) via `subscription_type_id`
* [subscription_type](/tables/subscription_type.md) via `parent_type_id`
* [subscription_type_attr](/tables/subscription_type_attr.md) via `subscription_type_id`

# Examples

```sql
SELECT * FROM "public"."subscription_type" LIMIT 10;
```
