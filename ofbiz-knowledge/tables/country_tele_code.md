---
type: PostgreSQL Table
title: public.country_tele_code
description: OFBiz other table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/country_tele_code
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
row_estimate: 239
---

# public.country_tele_code

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `country_code` | character varying(20) | no |  | PK |  |
| `tele_code` | character varying(60) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `country_code` references [country_code](/tables/country_code.md) (`country_code`)

# Examples

```sql
SELECT * FROM "public"."country_tele_code" LIMIT 10;
```
