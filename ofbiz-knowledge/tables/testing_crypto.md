---
type: PostgreSQL Table
title: public.testing_crypto
description: OFBiz other table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/testing_crypto
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.testing_crypto

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `testing_crypto_id` | character varying(20) | no |  | PK |  |
| `testing_crypto_type_id` | character varying(20) | yes |  |  |  |
| `unencrypted_value` | character varying(255) | yes |  |  |  |
| `encrypted_value` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Examples

```sql
SELECT * FROM "public"."testing_crypto" LIMIT 10;
```
