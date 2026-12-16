---
type: PostgreSQL Table
title: public.segment_group_classification
description: OFBiz marketing table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/segment_group_classification
tags: [ofbiz, marketing]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: marketing
contains_pii: false
classified_by: rules
---

# public.segment_group_classification

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `segment_group_id` | character varying(20) | no |  | PK |  |
| `party_classification_group_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `party_classification_group_id` references [party_classification_group](/tables/party_classification_group.md) (`party_classification_group_id`)
* `segment_group_id` references [segment_group](/tables/segment_group.md) (`segment_group_id`)

# Examples

```sql
SELECT * FROM "public"."segment_group_classification" LIMIT 10;
```
