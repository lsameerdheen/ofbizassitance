---
type: PostgreSQL Table
title: public.server_hit_bin
description: OFBiz other table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/server_hit_bin
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.server_hit_bin

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `server_hit_bin_id` | character varying(20) | no |  | PK |  |
| `content_id` | character varying(255) | yes |  |  |  |
| `hit_type_id` | character varying(20) | yes |  | FK |  |
| `server_ip_address` | character varying(20) | yes |  |  |  |
| `server_host_name` | character varying(255) | yes |  |  |  |
| `bin_start_date_time` | timestamp with time zone | yes |  |  |  |
| `bin_end_date_time` | timestamp with time zone | yes |  |  |  |
| `number_hits` | numeric(20,0) | yes |  |  |  |
| `total_time_millis` | numeric(20,0) | yes |  |  |  |
| `min_time_millis` | numeric(20,0) | yes |  |  |  |
| `max_time_millis` | numeric(20,0) | yes |  |  |  |
| `internal_content_id` | character varying(20) | yes |  |  |  |

# Relationships

* `hit_type_id` references [server_hit_type](/tables/server_hit_type.md) (`hit_type_id`)

# Examples

```sql
SELECT * FROM "public"."server_hit_bin" LIMIT 10;
```
