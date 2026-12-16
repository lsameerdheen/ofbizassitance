---
type: PostgreSQL Table
title: public.web_site
description: OFBiz content table with 21 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/web_site
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
---

# public.web_site

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `web_site_id` | character varying(20) | no |  | PK |  |
| `site_name` | character varying(100) | yes |  |  |  |
| `http_host` | character varying(255) | yes |  |  |  |
| `http_port` | character varying(10) | yes |  |  |  |
| `https_host` | character varying(255) | yes |  |  |  |
| `https_port` | character varying(10) | yes |  |  |  |
| `enable_https` | character(1) | yes |  |  |  |
| `webapp_path` | character varying(255) | yes |  |  |  |
| `standard_content_prefix` | character varying(2000) | yes |  |  |  |
| `secure_content_prefix` | character varying(2000) | yes |  |  |  |
| `cookie_domain` | character varying(255) | yes |  |  |  |
| `visual_theme_set_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `product_store_id` | character varying(20) | yes |  | FK |  |
| `allow_product_store_change` | character(1) | yes |  |  |  |
| `hosted_path_alias` | character varying(60) | yes |  |  |  |
| `is_default` | character(1) | yes |  |  |  |
| `display_maintenance_page` | character(1) | yes |  |  |  |

# Relationships

* `product_store_id` references [product_store](/tables/product_store.md) (`product_store_id`)
* `visual_theme_set_id` references [visual_theme_set](/tables/visual_theme_set.md) (`visual_theme_set_id`)

# Referenced by

* [order_header](/tables/order_header.md) via `web_site_id`
* [subscription_resource](/tables/subscription_resource.md) via `web_site_id`
* [web_page](/tables/web_page.md) via `web_site_id`
* [web_site_contact_list](/tables/web_site_contact_list.md) via `web_site_id`
* [web_site_content](/tables/web_site_content.md) via `web_site_id`
* [web_site_path_alias](/tables/web_site_path_alias.md) via `web_site_id`
* [web_site_role](/tables/web_site_role.md) via `web_site_id`

# Examples

```sql
SELECT * FROM "public"."web_site" LIMIT 10;
```
