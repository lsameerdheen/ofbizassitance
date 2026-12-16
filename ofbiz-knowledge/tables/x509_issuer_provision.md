---
type: PostgreSQL Table
title: public.x509_issuer_provision
description: OFBiz other table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/x509_issuer_provision
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.x509_issuer_provision

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `cert_provision_id` | character varying(20) | no |  | PK |  |
| `common_name` | character varying(255) | yes |  |  |  |
| `organizational_unit` | character varying(255) | yes |  |  |  |
| `organization_name` | character varying(255) | yes |  |  |  |
| `city_locality` | character varying(255) | yes |  |  |  |
| `state_province` | character varying(255) | yes |  |  |  |
| `country` | character varying(255) | yes |  |  |  |
| `serial_number` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Examples

```sql
SELECT * FROM "public"."x509_issuer_provision" LIMIT 10;
```
