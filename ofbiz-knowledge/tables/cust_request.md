---
type: PostgreSQL Table
title: public.cust_request
description: OFBiz other table with 31 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/cust_request
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.cust_request

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `cust_request_id` | character varying(20) | no |  | PK |  |
| `cust_request_type_id` | character varying(20) | yes |  | FK |  |
| `cust_request_category_id` | character varying(20) | yes |  | FK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `from_party_id` | character varying(20) | yes |  | FK |  |
| `priority` | numeric(20,0) | yes |  |  |  |
| `cust_request_date` | timestamp with time zone | yes |  |  |  |
| `response_required_date` | timestamp with time zone | yes |  |  |  |
| `cust_request_name` | character varying(100) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `maximum_amount_uom_id` | character varying(20) | yes |  | FK |  |
| `product_store_id` | character varying(20) | yes |  | FK |  |
| `sales_channel_enum_id` | character varying(20) | yes |  | FK |  |
| `fulfill_contact_mech_id` | character varying(20) | yes |  | FK |  |
| `currency_uom_id` | character varying(20) | yes |  | FK |  |
| `open_date_time` | timestamp with time zone | yes |  |  |  |
| `closed_date_time` | timestamp with time zone | yes |  |  |  |
| `internal_comment` | character varying(255) | yes |  |  |  |
| `reason` | character varying(255) | yes |  |  |  |
| `created_date` | timestamp with time zone | yes |  |  |  |
| `created_by_user_login` | character varying(255) | yes |  |  |  |
| `last_modified_date` | timestamp with time zone | yes |  |  |  |
| `last_modified_by_user_login` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `cust_estimated_milli_seconds` | double precision | yes |  |  |  |
| `cust_sequence_num` | numeric(20,0) | yes |  |  |  |
| `parent_cust_request_id` | character varying(20) | yes |  | FK |  |
| `billed` | character(1) | yes |  |  |  |

# Relationships

* `maximum_amount_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `cust_request_category_id` references [cust_request_category](/tables/cust_request_category.md) (`cust_request_category_id`)
* `sales_channel_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `from_party_id` references [party](/tables/party.md) (`party_id`)
* `fulfill_contact_mech_id` references [contact_mech](/tables/contact_mech.md) (`contact_mech_id`)
* `parent_cust_request_id` references [cust_request](/tables/cust_request.md) (`cust_request_id`)
* `product_store_id` references [product_store](/tables/product_store.md) (`product_store_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `cust_request_type_id` references [cust_request_type](/tables/cust_request_type.md) (`cust_request_type_id`)

# Referenced by

* [cust_request](/tables/cust_request.md) via `parent_cust_request_id`
* [cust_request_attribute](/tables/cust_request_attribute.md) via `cust_request_id`
* [cust_request_comm_event](/tables/cust_request_comm_event.md) via `cust_request_id`
* [cust_request_content](/tables/cust_request_content.md) via `cust_request_id`
* [cust_request_item](/tables/cust_request_item.md) via `cust_request_id`
* [cust_request_note](/tables/cust_request_note.md) via `cust_request_id`
* [cust_request_party](/tables/cust_request_party.md) via `cust_request_id`
* [cust_request_status](/tables/cust_request_status.md) via `cust_request_id`
* [cust_request_work_effort](/tables/cust_request_work_effort.md) via `cust_request_id`
* [quote_item](/tables/quote_item.md) via `cust_request_id`
* [responding_party](/tables/responding_party.md) via `cust_request_id`

# Examples

```sql
SELECT * FROM "public"."cust_request" LIMIT 10;
```
