---
type: PostgreSQL Table
title: public.address_match_map
description: OFBiz other table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/address_match_map
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.address_match_map

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `map_key` | character varying(255) | no |  | PK |  |
| `map_value` | character varying(255) | no |  | PK |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Examples

```sql
SELECT * FROM "public"."address_match_map" LIMIT 10;
```
