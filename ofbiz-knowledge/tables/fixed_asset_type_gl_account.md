---
type: PostgreSQL Table
title: public.fixed_asset_type_gl_account
description: OFBiz accounting table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/fixed_asset_type_gl_account
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.fixed_asset_type_gl_account

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `fixed_asset_type_id` | character varying(20) | no |  | PK |  |
| `fixed_asset_id` | character varying(20) | no |  | PK |  |
| `organization_party_id` | character varying(20) | no |  | PK |  |
| `asset_gl_account_id` | character varying(20) | yes |  | FK |  |
| `acc_dep_gl_account_id` | character varying(20) | yes |  | FK |  |
| `dep_gl_account_id` | character varying(20) | yes |  | FK |  |
| `profit_gl_account_id` | character varying(20) | yes |  | FK |  |
| `loss_gl_account_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `acc_dep_gl_account_id` references [gl_account](/tables/gl_account.md) (`gl_account_id`)
* `asset_gl_account_id` references [gl_account](/tables/gl_account.md) (`gl_account_id`)
* `dep_gl_account_id` references [gl_account](/tables/gl_account.md) (`gl_account_id`)
* `loss_gl_account_id` references [gl_account](/tables/gl_account.md) (`gl_account_id`)
* `organization_party_id` references [party](/tables/party.md) (`party_id`)
* `profit_gl_account_id` references [gl_account](/tables/gl_account.md) (`gl_account_id`)

# Examples

```sql
SELECT * FROM "public"."fixed_asset_type_gl_account" LIMIT 10;
```
