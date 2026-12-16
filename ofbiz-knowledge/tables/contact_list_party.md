---
type: PostgreSQL Table
title: public.contact_list_party
description: OFBiz marketing table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/contact_list_party
tags: [ofbiz, marketing]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: marketing
contains_pii: false
classified_by: rules
---

# public.contact_list_party

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `contact_list_id` | character varying(20) | no |  | PK |  |
| `party_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `preferred_contact_mech_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `contact_list_id` references [contact_list](/tables/contact_list.md) (`contact_list_id`)
* `preferred_contact_mech_id` references [contact_mech](/tables/contact_mech.md) (`contact_mech_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)

# Referenced by

* [contact_list_party_status](/tables/contact_list_party_status.md) via `contact_list_id, party_id, from_date`

# Examples

```sql
SELECT * FROM "public"."contact_list_party" LIMIT 10;
```
