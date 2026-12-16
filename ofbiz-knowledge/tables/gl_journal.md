---
type: PostgreSQL Table
title: public.gl_journal
description: OFBiz accounting table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/gl_journal
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.gl_journal

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `gl_journal_id` | character varying(20) | no |  | PK |  |
| `gl_journal_name` | character varying(100) | yes |  |  |  |
| `organization_party_id` | character varying(20) | yes |  | FK |  |
| `is_posted` | character(1) | yes |  |  |  |
| `posted_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `organization_party_id` references [party](/tables/party.md) (`party_id`)

# Referenced by

* [acctg_trans](/tables/acctg_trans.md) via `gl_journal_id`
* [party_acctg_preference](/tables/party_acctg_preference.md) via `error_gl_journal_id`

# Examples

```sql
SELECT * FROM "public"."gl_journal" LIMIT 10;
```
