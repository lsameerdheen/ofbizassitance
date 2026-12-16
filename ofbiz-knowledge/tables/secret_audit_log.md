---
type: PostgreSQL Table
title: public.secret_audit_log
description: OFBiz other table with 18 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/secret_audit_log
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.secret_audit_log

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `secret_audit_log_id` | character varying(20) | no |  | PK |  |
| `audit_timestamp` | timestamp with time zone | yes |  |  |  |
| `user_login_id` | character varying(255) | yes |  |  |  |
| `client_ip_address` | character varying(255) | yes |  |  |  |
| `secret_key_ref` | character varying(100) | yes |  |  |  |
| `secret_target` | character varying(100) | yes |  |  |  |
| `audit_action` | character varying(100) | yes |  |  |  |
| `access_mode` | character varying(100) | yes |  |  |  |
| `provider_type` | character varying(100) | yes |  |  |  |
| `deployment_mode` | character varying(100) | yes |  |  |  |
| `outcome` | character varying(100) | yes |  |  |  |
| `error_category` | character varying(60) | yes |  |  |  |
| `system_resource_id` | character varying(60) | yes |  |  |  |
| `system_property_id` | character varying(60) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Examples

```sql
SELECT * FROM "public"."secret_audit_log" LIMIT 10;
```
