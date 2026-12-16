---
type: PostgreSQL Table
title: public.return_contact_mech
description: OFBiz order table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/return_contact_mech
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.return_contact_mech

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `return_id` | character varying(20) | no |  | PK |  |
| `contact_mech_purpose_type_id` | character varying(20) | no |  | PK |  |
| `contact_mech_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `contact_mech_id` references [contact_mech](/tables/contact_mech.md) (`contact_mech_id`)
* `contact_mech_purpose_type_id` references [contact_mech_purpose_type](/tables/contact_mech_purpose_type.md) (`contact_mech_purpose_type_id`)
* `return_id` references [return_header](/tables/return_header.md) (`return_id`)

# Examples

```sql
SELECT * FROM "public"."return_contact_mech" LIMIT 10;
```
