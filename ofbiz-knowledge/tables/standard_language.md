---
type: PostgreSQL Table
title: public.standard_language
description: OFBiz other table with 11 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/standard_language
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
row_estimate: 433
---

# public.standard_language

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `standard_language_id` | character varying(20) | no |  | PK |  |
| `lang_code3t` | character varying(10) | yes |  |  |  |
| `lang_code3b` | character varying(10) | yes |  |  |  |
| `lang_code2` | character varying(10) | yes |  |  |  |
| `lang_name` | character varying(60) | yes |  |  |  |
| `lang_family` | character varying(60) | yes |  |  |  |
| `lang_charset` | character varying(60) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Examples

```sql
SELECT * FROM "public"."standard_language" LIMIT 10;
```
