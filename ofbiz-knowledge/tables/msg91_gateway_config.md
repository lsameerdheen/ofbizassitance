---
type: PostgreSQL Table
title: public.msg91_gateway_config
description: OFBiz other table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/msg91_gateway_config
tags: [ofbiz, other, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: true
classified_by: rules
---

# public.msg91_gateway_config

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `telecom_gateway_config_id` | character varying(20) | no |  | PK |  |
| `api_url` | character varying(255) | yes |  |  |  |
| `country` | character varying(60) | yes |  |  |  |
| `route` | character varying(60) | yes |  |  |  |
| `authkey` | character varying(255) | yes |  |  |  |
| `sender` | character varying(60) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `telecom_gateway_config_id` references [telecom_gateway_config](/tables/telecom_gateway_config.md) (`telecom_gateway_config_id`)

# Examples

```sql
SELECT * FROM "public"."msg91_gateway_config" LIMIT 10;
```
