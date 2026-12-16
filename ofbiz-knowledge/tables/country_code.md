---
type: PostgreSQL Table
title: public.country_code
description: OFBiz other table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/country_code
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
row_estimate: 255
---

# public.country_code

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `country_code` | character varying(20) | no |  | PK |  |
| `country_abbr` | character varying(60) | yes |  |  |  |
| `country_number` | character varying(60) | yes |  |  |  |
| `country_name` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [country_capital](/tables/country_capital.md) via `country_code`
* [country_tele_code](/tables/country_tele_code.md) via `country_code`

# Examples

```sql
SELECT * FROM "public"."country_code" LIMIT 10;
```
