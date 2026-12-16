---
type: PostgreSQL Table
title: public.keyword_thesaurus
description: OFBiz other table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/keyword_thesaurus
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.keyword_thesaurus

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `entered_keyword` | character varying(255) | no |  | PK |  |
| `alternate_keyword` | character varying(255) | no |  | PK |  |
| `relationship_enum_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `relationship_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)

# Examples

```sql
SELECT * FROM "public"."keyword_thesaurus" LIMIT 10;
```
