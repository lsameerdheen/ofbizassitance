---
type: PostgreSQL Table
title: public.mail_smtp_config
description: OFBiz other table with 21 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/mail_smtp_config
tags: [ofbiz, other, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: true
classified_by: rules
---

# public.mail_smtp_config

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `mail_smtp_config_id` | character varying(20) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `relay_host` | character varying(255) | yes |  |  |  |
| `port` | character varying(255) | yes |  |  |  |
| `starttls_enable` | character(1) | yes |  |  |  |
| `socket_factory_port` | character varying(255) | yes |  |  |  |
| `socket_factory_class` | character varying(255) | yes |  |  |  |
| `socket_factory_fallback` | character varying(255) | yes |  |  |  |
| `send_partial` | character(1) | yes |  |  |  |
| `auth_mechanism` | character varying(255) | yes |  |  |  |
| `auth_user` | character varying(255) | yes |  |  |  |
| `auth_password` | character varying(255) | yes |  |  |  |
| `oauth2_client_id` | character varying(255) | yes |  |  |  |
| `oauth2_client_secret` | character varying(255) | yes |  |  |  |
| `oauth2_refresh_token` | text | yes |  |  |  |
| `oauth2_token_endpoint` | character varying(255) | yes |  |  |  |
| `oauth2_scope` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [mail_dkim_config](/tables/mail_dkim_config.md) via `mail_smtp_config_id`

# Examples

```sql
SELECT * FROM "public"."mail_smtp_config" LIMIT 10;
```
