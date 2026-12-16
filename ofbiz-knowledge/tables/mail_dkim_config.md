---
type: PostgreSQL Table
title: public.mail_dkim_config
description: OFBiz other table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/mail_dkim_config
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.mail_dkim_config

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `mail_dkim_config_id` | character varying(20) | no |  | PK |  |
| `mail_smtp_config_id` | character varying(20) | yes |  | FK |  |
| `signing_domain` | character varying(255) | yes |  |  |  |
| `selector` | character varying(255) | yes |  |  |  |
| `private_key` | text | yes |  |  |  |
| `enabled` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `mail_smtp_config_id` references [mail_smtp_config](/tables/mail_smtp_config.md) (`mail_smtp_config_id`)

# Examples

```sql
SELECT * FROM "public"."mail_dkim_config" LIMIT 10;
```
