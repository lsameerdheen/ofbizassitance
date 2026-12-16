---
type: PostgreSQL Table
title: public.agreement_facility_appl
description: OFBiz order table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/agreement_facility_appl
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.agreement_facility_appl

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `agreement_id` | character varying(20) | no |  | PK |  |
| `agreement_item_seq_id` | character varying(20) | no |  | PK |  |
| `facility_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `agreement_id, agreement_item_seq_id` references [agreement_item](/tables/agreement_item.md) (`agreement_id, agreement_item_seq_id`)
* `facility_id` references [facility](/tables/facility.md) (`facility_id`)

# Examples

```sql
SELECT * FROM "public"."agreement_facility_appl" LIMIT 10;
```
