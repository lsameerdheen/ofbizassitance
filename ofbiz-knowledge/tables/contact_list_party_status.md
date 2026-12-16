---
type: PostgreSQL Table
title: public.contact_list_party_status
description: OFBiz marketing table with 11 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/contact_list_party_status
tags: [ofbiz, marketing]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: marketing
contains_pii: false
classified_by: rules
---

# public.contact_list_party_status

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `contact_list_id` | character varying(20) | no |  | PK |  |
| `party_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `status_date` | timestamp with time zone | no |  | PK |  |
| `status_id` | character varying(20) | yes |  |  |  |
| `set_by_user_login_id` | character varying(255) | yes |  |  |  |
| `opt_in_verify_code` | character varying(60) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `contact_list_id, party_id, from_date` references [contact_list_party](/tables/contact_list_party.md) (`contact_list_id, party_id, from_date`)

# Examples

```sql
SELECT * FROM "public"."contact_list_party_status" LIMIT 10;
```
