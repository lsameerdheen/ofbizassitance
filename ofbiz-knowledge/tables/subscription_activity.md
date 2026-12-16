---
type: PostgreSQL Table
title: public.subscription_activity
description: OFBiz marketing table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/subscription_activity
tags: [ofbiz, marketing]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: marketing
contains_pii: false
classified_by: rules
---

# public.subscription_activity

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `subscription_activity_id` | character varying(20) | no |  | PK |  |
| `comments` | character varying(255) | yes |  |  |  |
| `date_sent` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [subscription_fulfillment_piece](/tables/subscription_fulfillment_piece.md) via `subscription_activity_id`

# Examples

```sql
SELECT * FROM "public"."subscription_activity" LIMIT 10;
```
