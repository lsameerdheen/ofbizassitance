---
type: PostgreSQL Table
title: public.server_hit
description: OFBiz other table with 16 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/server_hit
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.server_hit

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `visit_id` | character varying(20) | no |  | PK |  |
| `content_id` | character varying(255) | no |  | PK |  |
| `hit_start_date_time` | timestamp with time zone | no |  | PK |  |
| `hit_type_id` | character varying(20) | no |  | PK |  |
| `num_of_bytes` | numeric(20,0) | yes |  |  |  |
| `running_time_millis` | numeric(20,0) | yes |  |  |  |
| `user_login_id` | character varying(255) | yes |  |  |  |
| `status_id` | character varying(20) | yes |  |  |  |
| `request_url` | character varying(2000) | yes |  |  |  |
| `referrer_url` | character varying(2000) | yes |  |  |  |
| `server_ip_address` | character varying(20) | yes |  |  |  |
| `server_host_name` | character varying(255) | yes |  |  |  |
| `internal_content_id` | character varying(20) | yes |  |  |  |
| `party_id` | character varying(20) | yes |  |  |  |
| `id_by_ip_contact_mech_id` | character varying(20) | yes |  |  |  |
| `ref_by_web_contact_mech_id` | character varying(20) | yes |  |  |  |

# Relationships

* `hit_type_id` references [server_hit_type](/tables/server_hit_type.md) (`hit_type_id`)
* `visit_id` references [visit](/tables/visit.md) (`visit_id`)

# Examples

```sql
SELECT * FROM "public"."server_hit" LIMIT 10;
```
