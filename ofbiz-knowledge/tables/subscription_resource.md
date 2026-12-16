---
type: PostgreSQL Table
title: public.subscription_resource
description: OFBiz marketing table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/subscription_resource
tags: [ofbiz, marketing]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: marketing
contains_pii: false
classified_by: rules
---

# public.subscription_resource

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `subscription_resource_id` | character varying(20) | no |  | PK |  |
| `parent_resource_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `content_id` | character varying(20) | yes |  | FK |  |
| `web_site_id` | character varying(20) | yes |  | FK |  |
| `service_name_on_expiry` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `content_id` references [content](/tables/content.md) (`content_id`)
* `parent_resource_id` references [subscription_resource](/tables/subscription_resource.md) (`subscription_resource_id`)
* `web_site_id` references [web_site](/tables/web_site.md) (`web_site_id`)

# Referenced by

* [product_subscription_resource](/tables/product_subscription_resource.md) via `subscription_resource_id`
* [subscription](/tables/subscription.md) via `subscription_resource_id`
* [subscription_resource](/tables/subscription_resource.md) via `parent_resource_id`

# Examples

```sql
SELECT * FROM "public"."subscription_resource" LIMIT 10;
```
