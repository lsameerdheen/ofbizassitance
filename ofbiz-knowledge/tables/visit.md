---
type: PostgreSQL Table
title: public.visit
description: OFBiz other table with 26 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/visit
tags: [ofbiz, other, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: true
classified_by: rules
---

# public.visit

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `visit_id` | character varying(20) | no |  | PK |  |
| `visitor_id` | character varying(20) | yes |  | FK |  |
| `user_login_id` | character varying(255) | yes |  |  |  |
| `user_created` | character(1) | yes |  |  |  |
| `session_id` | character varying(255) | yes |  |  |  |
| `server_ip_address` | character varying(20) | yes |  |  |  |
| `server_host_name` | character varying(255) | yes |  |  |  |
| `webapp_name` | character varying(60) | yes |  |  |  |
| `initial_locale` | character varying(60) | yes |  |  |  |
| `initial_request` | character varying(2000) | yes |  |  |  |
| `initial_referrer` | character varying(2000) | yes |  |  |  |
| `initial_user_agent` | character varying(255) | yes |  |  |  |
| `user_agent_id` | character varying(20) | yes |  | FK |  |
| `client_ip_address` | character varying(60) | yes |  |  |  |
| `client_host_name` | character varying(255) | yes |  |  |  |
| `client_user` | character varying(60) | yes |  |  |  |
| `client_ip_isp_name` | character varying(60) | yes |  |  |  |
| `client_ip_postal_code` | character varying(60) | yes |  |  |  |
| `cookie` | character varying(60) | yes |  |  |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `client_ip_state_prov_geo_id` | character varying(20) | yes |  |  |  |
| `client_ip_country_geo_id` | character varying(20) | yes |  |  |  |
| `contact_mech_id` | character varying(20) | yes |  |  |  |
| `party_id` | character varying(20) | yes |  |  |  |
| `role_type_id` | character varying(20) | yes |  |  |  |

# Relationships

* `user_agent_id` references [user_agent](/tables/user_agent.md) (`user_agent_id`)
* `visitor_id` references [visitor](/tables/visitor.md) (`visitor_id`)

# Referenced by

* [server_hit](/tables/server_hit.md) via `visit_id`

# Examples

```sql
SELECT * FROM "public"."visit" LIMIT 10;
```
