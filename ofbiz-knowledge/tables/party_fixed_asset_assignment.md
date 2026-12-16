---
type: PostgreSQL Table
title: public.party_fixed_asset_assignment
description: OFBiz party table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/party_fixed_asset_assignment
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.party_fixed_asset_assignment

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_id` | character varying(20) | no |  | PK |  |
| `role_type_id` | character varying(20) | no |  | PK |  |
| `fixed_asset_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `allocated_date` | timestamp with time zone | yes |  |  |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `comments` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `fixed_asset_id` references [fixed_asset](/tables/fixed_asset.md) (`fixed_asset_id`)
* `party_id, role_type_id` references [party_role](/tables/party_role.md) (`party_id, role_type_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)

# Examples

```sql
SELECT * FROM "public"."party_fixed_asset_assignment" LIMIT 10;
```
