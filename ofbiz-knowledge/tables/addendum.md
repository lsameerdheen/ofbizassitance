---
type: PostgreSQL Table
title: public.addendum
description: OFBiz other table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/addendum
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.addendum

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `addendum_id` | character varying(20) | no |  | PK |  |
| `agreement_id` | character varying(20) | yes |  | FK |  |
| `agreement_item_seq_id` | character varying(20) | yes |  | FK |  |
| `addendum_creation_date` | timestamp with time zone | yes |  |  |  |
| `addendum_effective_date` | timestamp with time zone | yes |  |  |  |
| `addendum_text` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `agreement_id` references [agreement](/tables/agreement.md) (`agreement_id`)
* `agreement_id, agreement_item_seq_id` references [agreement_item](/tables/agreement_item.md) (`agreement_id, agreement_item_seq_id`)

# Examples

```sql
SELECT * FROM "public"."addendum" LIMIT 10;
```
