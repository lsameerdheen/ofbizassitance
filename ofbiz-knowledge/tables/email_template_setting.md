---
type: PostgreSQL Table
title: public.email_template_setting
description: OFBiz party table with 14 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/email_template_setting
tags: [ofbiz, party, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: true
classified_by: rules
---

# public.email_template_setting

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `email_template_setting_id` | character varying(20) | no |  | PK |  |
| `email_type` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `body_screen_location` | character varying(255) | yes |  |  |  |
| `xslfo_attach_screen_location` | character varying(255) | yes |  |  |  |
| `from_address` | character varying(320) | yes |  |  |  |
| `cc_address` | character varying(320) | yes |  |  |  |
| `bcc_address` | character varying(320) | yes |  |  |  |
| `subject` | character varying(255) | yes |  |  |  |
| `content_type` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `email_type` references [enumeration](/tables/enumeration.md) (`enum_id`)

# Examples

```sql
SELECT * FROM "public"."email_template_setting" LIMIT 10;
```
