---
type: PostgreSQL Table
title: public.variance_reason_gl_account
description: OFBiz facility_inventory table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/variance_reason_gl_account
tags: [ofbiz, facility_inventory]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: facility_inventory
contains_pii: false
classified_by: rules
---

# public.variance_reason_gl_account

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `variance_reason_id` | character varying(20) | no |  | PK |  |
| `organization_party_id` | character varying(20) | no |  | PK |  |
| `gl_account_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `gl_account_id` references [gl_account](/tables/gl_account.md) (`gl_account_id`)
* `organization_party_id` references [party](/tables/party.md) (`party_id`)
* `variance_reason_id` references [variance_reason](/tables/variance_reason.md) (`variance_reason_id`)

# Examples

```sql
SELECT * FROM "public"."variance_reason_gl_account" LIMIT 10;
```
