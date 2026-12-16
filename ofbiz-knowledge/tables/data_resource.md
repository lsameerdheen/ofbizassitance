---
type: PostgreSQL Table
title: public.data_resource
description: OFBiz content table with 23 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/data_resource
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
row_estimate: 392
---

# public.data_resource

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `data_resource_id` | character varying(20) | no |  | PK |  |
| `data_resource_type_id` | character varying(20) | yes |  | FK |  |
| `data_template_type_id` | character varying(20) | yes |  | FK |  |
| `data_category_id` | character varying(20) | yes |  | FK |  |
| `data_source_id` | character varying(20) | yes |  | FK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `data_resource_name` | character varying(255) | yes |  |  |  |
| `locale_string` | character varying(10) | yes |  |  |  |
| `mime_type_id` | character varying(255) | yes |  |  |  |
| `character_set_id` | character varying(60) | yes |  | FK |  |
| `object_info` | character varying(255) | yes |  |  |  |
| `survey_id` | character varying(20) | yes |  | FK |  |
| `survey_response_id` | character varying(20) | yes |  | FK |  |
| `related_detail_id` | character varying(20) | yes |  |  |  |
| `is_public` | character(1) | yes |  |  |  |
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
* `data_source_id` references [data_source](/tables/data_source.md) (`data_source_id`)
* `last_modified_by_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)
* `survey_id` references [survey](/tables/survey.md) (`survey_id`)
* `survey_response_id` references [survey_response](/tables/survey_response.md) (`survey_response_id`)
* `data_category_id` references [data_category](/tables/data_category.md) (`data_category_id`)
* `data_template_type_id` references [data_template_type](/tables/data_template_type.md) (`data_template_type_id`)
* `data_resource_type_id` references [data_resource_type](/tables/data_resource_type.md) (`data_resource_type_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)

# Referenced by

* [audio_data_resource](/tables/audio_data_resource.md) via `data_resource_id`
* [content](/tables/content.md) via `data_resource_id`
* [content](/tables/content.md) via `template_data_resource_id`
* [content_revision_item](/tables/content_revision_item.md) via `new_data_resource_id`
* [content_revision_item](/tables/content_revision_item.md) via `old_data_resource_id`
* [data_resource_attribute](/tables/data_resource_attribute.md) via `data_resource_id`
* [data_resource_meta_data](/tables/data_resource_meta_data.md) via `data_resource_id`
* [data_resource_purpose](/tables/data_resource_purpose.md) via `data_resource_id`
* [data_resource_role](/tables/data_resource_role.md) via `data_resource_id`
* [electronic_text](/tables/electronic_text.md) via `data_resource_id`
* [image_data_resource](/tables/image_data_resource.md) via `data_resource_id`
* [other_data_resource](/tables/other_data_resource.md) via `data_resource_id`
* [product_feature_data_resource](/tables/product_feature_data_resource.md) via `data_resource_id`
* [video_data_resource](/tables/video_data_resource.md) via `data_resource_id`

# Examples

```sql
SELECT * FROM "public"."data_resource" LIMIT 10;
```
