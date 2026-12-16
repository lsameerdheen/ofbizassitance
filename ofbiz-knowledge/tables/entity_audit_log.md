---
type: PostgreSQL Table
title: public.entity_audit_log
description: OFBiz other table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/entity_audit_log
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.entity_audit_log

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `audit_history_seq_id` | character varying(20) | no |  | PK |  |
| `changed_entity_name` | character varying(255) | yes |  |  |  |
| `changed_field_name` | character varying(255) | yes |  |  |  |
| `pk_combined_value_text` | character varying(255) | yes |  |  |  |
| `old_value_text` | character varying(255) | yes |  |  |  |
| `new_value_text` | character varying(255) | yes |  |  |  |
| `changed_date` | timestamp with time zone | yes |  |  |  |
| `changed_by_info` | character varying(255) | yes |  |  |  |
| `changed_session_info` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Examples

```sql
SELECT * FROM "public"."entity_audit_log" LIMIT 10;
```
