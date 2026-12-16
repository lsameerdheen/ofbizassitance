---
type: PostgreSQL Table
title: public.unemployment_claim
description: OFBiz humanres table with 14 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/unemployment_claim
tags: [ofbiz, humanres]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: humanres
contains_pii: false
classified_by: rules
---

# public.unemployment_claim

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `unemployment_claim_id` | character varying(20) | no |  | PK |  |
| `unemployment_claim_date` | timestamp with time zone | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `status_id` | character varying(20) | yes |  |  |  |
| `party_id_from` | character varying(20) | yes |  |  |  |
| `party_id_to` | character varying(20) | yes |  |  |  |
| `role_type_id_from` | character varying(20) | yes |  |  |  |
| `role_type_id_to` | character varying(20) | yes |  |  |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Examples

```sql
SELECT * FROM "public"."unemployment_claim" LIMIT 10;
```
