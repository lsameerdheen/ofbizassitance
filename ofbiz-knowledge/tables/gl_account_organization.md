---
type: PostgreSQL Table
title: public.gl_account_organization
description: OFBiz accounting table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/gl_account_organization
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
row_estimate: 75
---

# public.gl_account_organization

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `gl_account_id` | character varying(20) | no |  | PK |  |
| `organization_party_id` | character varying(20) | no |  | PK |  |
| `role_type_id` | character varying(20) | yes |  |  |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `gl_account_id` references [gl_account](/tables/gl_account.md) (`gl_account_id`)
* `organization_party_id` references [party](/tables/party.md) (`party_id`)

# Referenced by

* [acctg_trans_entry](/tables/acctg_trans_entry.md) via `gl_account_id, organization_party_id`

# Examples

```sql
SELECT * FROM "public"."gl_account_organization" LIMIT 10;
```
