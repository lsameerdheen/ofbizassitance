---
type: PostgreSQL Table
title: public.party_classification_group
description: OFBiz party table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/party_classification_group
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.party_classification_group

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_classification_group_id` | character varying(20) | no |  | PK |  |
| `party_classification_type_id` | character varying(20) | yes |  | FK |  |
| `parent_group_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_group_id` references [party_classification_group](/tables/party_classification_group.md) (`party_classification_group_id`)
* `party_classification_type_id` references [party_classification_type](/tables/party_classification_type.md) (`party_classification_type_id`)

# Referenced by

* [market_interest](/tables/market_interest.md) via `party_classification_group_id`
* [party_classification](/tables/party_classification.md) via `party_classification_group_id`
* [party_classification_group](/tables/party_classification_group.md) via `parent_group_id`
* [segment_group_classification](/tables/segment_group_classification.md) via `party_classification_group_id`

# Examples

```sql
SELECT * FROM "public"."party_classification_group" LIMIT 10;
```
