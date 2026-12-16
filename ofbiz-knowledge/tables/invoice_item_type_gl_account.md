---
type: PostgreSQL Table
title: public.invoice_item_type_gl_account
description: OFBiz accounting table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/invoice_item_type_gl_account
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.invoice_item_type_gl_account

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `invoice_item_type_id` | character varying(20) | no |  | PK |  |
| `organization_party_id` | character varying(20) | no |  | PK |  |
| `gl_account_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `gl_account_id` references [gl_account](/tables/gl_account.md) (`gl_account_id`)
* `invoice_item_type_id` references [invoice_item_type](/tables/invoice_item_type.md) (`invoice_item_type_id`)
* `organization_party_id` references [party](/tables/party.md) (`party_id`)

# Examples

```sql
SELECT * FROM "public"."invoice_item_type_gl_account" LIMIT 10;
```
