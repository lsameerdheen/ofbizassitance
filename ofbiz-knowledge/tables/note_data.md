---
type: PostgreSQL Table
title: public.note_data
description: OFBiz other table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/note_data
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.note_data

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `note_id` | character varying(20) | no |  | PK |  |
| `note_name` | character varying(100) | yes |  |  |  |
| `note_info` | text | yes |  |  |  |
| `note_date_time` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `note_party` | character varying(20) | yes |  | FK |  |
| `more_info_url` | character varying(255) | yes |  |  |  |
| `more_info_item_id` | character varying(255) | yes |  |  |  |
| `more_info_item_name` | character varying(255) | yes |  |  |  |

# Relationships

* `note_party` references [party](/tables/party.md) (`party_id`)

# Referenced by

* [cust_request_item_note](/tables/cust_request_item_note.md) via `note_id`
* [cust_request_note](/tables/cust_request_note.md) via `note_id`
* [invoice_note](/tables/invoice_note.md) via `note_id`
* [marketing_campaign_note](/tables/marketing_campaign_note.md) via `note_id`
* [order_header_note](/tables/order_header_note.md) via `note_id`
* [party_note](/tables/party_note.md) via `note_id`
* [quote_note](/tables/quote_note.md) via `note_id`
* [work_effort](/tables/work_effort.md) via `note_id`
* [work_effort_note](/tables/work_effort_note.md) via `note_id`

# Examples

```sql
SELECT * FROM "public"."note_data" LIMIT 10;
```
