---
type: PostgreSQL Table
title: public.ftp_address
description: OFBiz other table with 14 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/ftp_address
tags: [ofbiz, other, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: true
classified_by: rules
---

# public.ftp_address

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `contact_mech_id` | character varying(20) | no |  | PK |  |
| `hostname` | character varying(255) | yes |  |  |  |
| `port` | numeric(20,0) | yes |  |  |  |
| `username` | character varying(255) | yes |  |  |  |
| `ftp_password` | character varying(255) | yes |  |  |  |
| `binary_transfer` | character(1) | yes |  |  |  |
| `file_path` | character varying(255) | yes |  |  |  |
| `zip_file` | character(1) | yes |  |  |  |
| `passive_mode` | character(1) | yes |  |  |  |
| `default_timeout` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `contact_mech_id` references [contact_mech](/tables/contact_mech.md) (`contact_mech_id`)

# Examples

```sql
SELECT * FROM "public"."ftp_address" LIMIT 10;
```
