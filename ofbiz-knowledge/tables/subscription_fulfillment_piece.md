---
type: PostgreSQL Table
title: public.subscription_fulfillment_piece
description: OFBiz marketing table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/subscription_fulfillment_piece
tags: [ofbiz, marketing]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: marketing
contains_pii: false
classified_by: rules
---

# public.subscription_fulfillment_piece

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `subscription_activity_id` | character varying(20) | no |  | PK |  |
| `subscription_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `subscription_id` references [subscription](/tables/subscription.md) (`subscription_id`)
* `subscription_activity_id` references [subscription_activity](/tables/subscription_activity.md) (`subscription_activity_id`)

# Examples

```sql
SELECT * FROM "public"."subscription_fulfillment_piece" LIMIT 10;
```
