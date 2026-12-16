---
type: PostgreSQL Table
title: public.party_tax_auth_info
description: OFBiz party table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/party_tax_auth_info
tags: [ofbiz, party, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: true
classified_by: rules
---

# public.party_tax_auth_info

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_id` | character varying(20) | no |  | PK |  |
| `tax_auth_geo_id` | character varying(20) | no |  | PK |  |
| `tax_auth_party_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `party_tax_id` | character varying(60) | yes |  |  |  |
| `is_exempt` | character(1) | yes |  |  |  |
| `is_nexus` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `party_id` references [party](/tables/party.md) (`party_id`)
* `tax_auth_geo_id, tax_auth_party_id` references [tax_authority](/tables/tax_authority.md) (`tax_auth_geo_id, tax_auth_party_id`)

# Examples

```sql
SELECT * FROM "public"."party_tax_auth_info" LIMIT 10;
```
