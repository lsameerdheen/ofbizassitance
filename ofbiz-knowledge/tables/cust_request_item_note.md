---
type: PostgreSQL Table
title: public.cust_request_item_note
description: OFBiz other table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/cust_request_item_note
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.cust_request_item_note

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `cust_request_id` | character varying(20) | no |  | PK |  |
| `cust_request_item_seq_id` | character varying(20) | no |  | PK |  |
| `note_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `cust_request_id, cust_request_item_seq_id` references [cust_request_item](/tables/cust_request_item.md) (`cust_request_id, cust_request_item_seq_id`)
* `note_id` references [note_data](/tables/note_data.md) (`note_id`)

# Examples

```sql
SELECT * FROM "public"."cust_request_item_note" LIMIT 10;
```
