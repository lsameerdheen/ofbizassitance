---
type: PostgreSQL Table
title: public.payment_gl_account_type_map
description: OFBiz accounting table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/payment_gl_account_type_map
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.payment_gl_account_type_map

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `payment_type_id` | character varying(20) | no |  | PK |  |
| `organization_party_id` | character varying(20) | no |  | PK |  |
| `gl_account_type_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `gl_account_type_id` references [gl_account_type](/tables/gl_account_type.md) (`gl_account_type_id`)
* `organization_party_id` references [party](/tables/party.md) (`party_id`)
* `payment_type_id` references [payment_type](/tables/payment_type.md) (`payment_type_id`)

# Examples

```sql
SELECT * FROM "public"."payment_gl_account_type_map" LIMIT 10;
```
