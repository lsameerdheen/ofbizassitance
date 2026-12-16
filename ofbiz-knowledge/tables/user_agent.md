---
type: PostgreSQL Table
title: public.user_agent
description: OFBiz other table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/user_agent
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.user_agent

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `user_agent_id` | character varying(20) | no |  | PK |  |
| `browser_type_id` | character varying(20) | yes |  | FK |  |
| `platform_type_id` | character varying(20) | yes |  | FK |  |
| `protocol_type_id` | character varying(20) | yes |  | FK |  |
| `user_agent_type_id` | character varying(20) | yes |  | FK |  |
| `user_agent_method_type_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `browser_type_id` references [browser_type](/tables/browser_type.md) (`browser_type_id`)
* `user_agent_method_type_id` references [user_agent_method_type](/tables/user_agent_method_type.md) (`user_agent_method_type_id`)
* `platform_type_id` references [platform_type](/tables/platform_type.md) (`platform_type_id`)
* `protocol_type_id` references [protocol_type](/tables/protocol_type.md) (`protocol_type_id`)
* `user_agent_type_id` references [user_agent_type](/tables/user_agent_type.md) (`user_agent_type_id`)

# Referenced by

* [visit](/tables/visit.md) via `user_agent_id`

# Examples

```sql
SELECT * FROM "public"."user_agent" LIMIT 10;
```
