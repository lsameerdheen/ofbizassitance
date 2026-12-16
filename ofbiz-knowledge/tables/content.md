---
type: PostgreSQL Table
title: public.content
description: OFBiz content table with 27 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/content
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
row_estimate: 396
---

# public.content

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `content_id` | character varying(20) | no |  | PK |  |
| `content_type_id` | character varying(20) | yes |  | FK |  |
| `owner_content_id` | character varying(20) | yes |  | FK |  |
| `decorator_content_id` | character varying(20) | yes |  | FK |  |
| `instance_of_content_id` | character varying(20) | yes |  | FK |  |
| `data_resource_id` | character varying(20) | yes |  | FK |  |
| `template_data_resource_id` | character varying(20) | yes |  | FK |  |
| `data_source_id` | character varying(20) | yes |  | FK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `privilege_enum_id` | character varying(20) | yes |  | FK |  |
| `service_name` | character varying(255) | yes |  |  |  |
| `custom_method_id` | character varying(20) | yes |  | FK |  |
| `content_name` | character varying(255) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `locale_string` | character varying(10) | yes |  |  |  |
| `mime_type_id` | character varying(255) | yes |  |  |  |
| `character_set_id` | character varying(60) | yes |  | FK |  |
| `child_leaf_count` | numeric(20,0) | yes |  |  |  |
| `child_branch_count` | numeric(20,0) | yes |  |  |  |
| `created_date` | timestamp with time zone | yes |  |  |  |
| `created_by_user_login` | character varying(255) | yes |  | FK |  |
| `last_modified_date` | timestamp with time zone | yes |  |  |  |
| `last_modified_by_user_login` | character varying(255) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `created_by_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)
* `character_set_id` references [character_set](/tables/character_set.md) (`character_set_id`)
* `custom_method_id` references [custom_method](/tables/custom_method.md) (`custom_method_id`)
* `decorator_content_id` references [content](/tables/content.md) (`content_id`)
* `data_source_id` references [data_source](/tables/data_source.md) (`data_source_id`)
* `instance_of_content_id` references [content](/tables/content.md) (`content_id`)
* `last_modified_by_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)
* `owner_content_id` references [content](/tables/content.md) (`content_id`)
* `privilege_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `data_resource_id` references [data_resource](/tables/data_resource.md) (`data_resource_id`)
* `template_data_resource_id` references [data_resource](/tables/data_resource.md) (`data_resource_id`)
* `content_type_id` references [content_type](/tables/content_type.md) (`content_type_id`)

# Referenced by

* [agreement_content](/tables/agreement_content.md) via `content_id`
* [comm_event_content_assoc](/tables/comm_event_content_assoc.md) via `content_id`
* [content](/tables/content.md) via `decorator_content_id`
* [content](/tables/content.md) via `instance_of_content_id`
* [content](/tables/content.md) via `owner_content_id`
* [content_approval](/tables/content_approval.md) via `content_id`
* [content_assoc](/tables/content_assoc.md) via `content_id`
* [content_assoc](/tables/content_assoc.md) via `content_id_to`
* [content_attribute](/tables/content_attribute.md) via `content_id`
* [content_keyword](/tables/content_keyword.md) via `content_id`
* [content_meta_data](/tables/content_meta_data.md) via `content_id`
* [content_purpose](/tables/content_purpose.md) via `content_id`
* [content_revision](/tables/content_revision.md) via `content_id`
* [content_role](/tables/content_role.md) via `content_id`
* [cust_request_content](/tables/cust_request_content.md) via `content_id`
* [facility_content](/tables/facility_content.md) via `content_id`
* [invoice_content](/tables/invoice_content.md) via `content_id`
* [order_content](/tables/order_content.md) via `content_id`
* [party_content](/tables/party_content.md) via `content_id`
* [payment_content](/tables/payment_content.md) via `content_id`
* [portal_page](/tables/portal_page.md) via `help_content_id`
* [prod_conf_item_content](/tables/prod_conf_item_content.md) via `content_id`
* [product_category_content](/tables/product_category_content.md) via `content_id`
* [product_content](/tables/product_content.md) via `content_id`
* [product_promo_content](/tables/product_promo_content.md) via `content_id`
* [subscription_resource](/tables/subscription_resource.md) via `content_id`
* [survey_response_answer](/tables/survey_response_answer.md) via `content_id`
* [web_page](/tables/web_page.md) via `content_id`
* [web_site_content](/tables/web_site_content.md) via `content_id`
* [web_site_path_alias](/tables/web_site_path_alias.md) via `content_id`
* [web_site_publish_point](/tables/web_site_publish_point.md) via `content_id`
* [work_effort_content](/tables/work_effort_content.md) via `content_id`

# Examples

```sql
SELECT * FROM "public"."content" LIMIT 10;
```
