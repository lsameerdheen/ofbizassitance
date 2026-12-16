---
type: PostgreSQL Table
title: public.email_address_verification
description: OFBiz party table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/email_address_verification
tags: [ofbiz, party, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: true
classified_by: rules
---

# public.email_address_verification

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `email_address` | character varying(255) | no |  | PK |  |
| `verify_hash` | character varying(255) | yes |  |  |  |
| `expire_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Examples

```sql
SELECT * FROM "public"."email_address_verification" LIMIT 10;
```
