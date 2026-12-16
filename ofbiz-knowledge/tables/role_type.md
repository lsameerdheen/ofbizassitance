---
type: PostgreSQL Table
title: public.role_type
description: OFBiz party table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/role_type
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
row_estimate: 93
---

# public.role_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `role_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [role_type](/tables/role_type.md) (`role_type_id`)

# Referenced by

* [acctg_trans](/tables/acctg_trans.md) via `role_type_id`
* [acctg_trans_entry](/tables/acctg_trans_entry.md) via `role_type_id`
* [communication_event](/tables/communication_event.md) via `role_type_id_from`
* [communication_event](/tables/communication_event.md) via `role_type_id_to`
* [content_approval](/tables/content_approval.md) via `role_type_id`
* [content_purpose_operation](/tables/content_purpose_operation.md) via `role_type_id`
* [facility_party](/tables/facility_party.md) via `role_type_id`
* [fixed_asset](/tables/fixed_asset.md) via `role_type_id`
* [invoice](/tables/invoice.md) via `role_type_id`
* [party_contact_mech](/tables/party_contact_mech.md) via `role_type_id`
* [party_invitation_role_assoc](/tables/party_invitation_role_assoc.md) via `role_type_id`
* [party_need](/tables/party_need.md) via `role_type_id`
* [party_relationship_type](/tables/party_relationship_type.md) via `role_type_id_valid_from`
* [party_relationship_type](/tables/party_relationship_type.md) via `role_type_id_valid_to`
* [party_role](/tables/party_role.md) via `role_type_id`
* [payment](/tables/payment.md) via `role_type_id_to`
* [product_content](/tables/product_content.md) via `use_role_type_id`
* [product_subscription_resource](/tables/product_subscription_resource.md) via `use_role_type_id`
* [role_type](/tables/role_type.md) via `parent_type_id`
* [role_type_attr](/tables/role_type_attr.md) via `role_type_id`
* [sales_opportunity_role](/tables/sales_opportunity_role.md) via `role_type_id`
* [shipment_cost_estimate](/tables/shipment_cost_estimate.md) via `role_type_id`
* [subscription](/tables/subscription.md) via `originated_from_role_type_id`
* [subscription](/tables/subscription.md) via `role_type_id`
* [valid_contact_mech_role](/tables/valid_contact_mech_role.md) via `role_type_id`

# Examples

```sql
SELECT * FROM "public"."role_type" LIMIT 10;
```
