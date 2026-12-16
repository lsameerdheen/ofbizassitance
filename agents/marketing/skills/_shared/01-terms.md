---
skill_id: ofbiz-marketing.shared.terms
parent_spec: OFBiz-MARKETING-CS-1.0
clauses: [2]
role: shared
status: normative
---

# Clause 2 — Terms

| Term | Meaning |
|------|---------|
| **Campaign** | A `marketing_campaign` record that groups outreach under one budget, window and status. |
| **Campaign role** | A `marketing_campaign_role` row attaching a `party_id` and `role_type_id` to a campaign for a validity window. |
| **Campaign price / promo** | A `marketing_campaign_price` / `marketing_campaign_promo` row attaching a `product_price_rule_id` / `product_promo_id` to a campaign. |
| **Contact list** | A `contact_list` of parties that can be targeted; typed by `contact_list_type_id`. |
| **Contact-list party** | A `contact_list_party` membership row; the privacy-sensitive link between a party and a list. |
| **Consent evidence** | A recorded opt-in: a `subscription_comm_event` row or a `contact_list_party_status` in an accepted status. |
| **Segment group** | A `segment_group` that groups parties by classification, geo or role. |
| **Subscription** | A `subscription` record describing a party's ongoing relationship (product, category, order). |
| **Subscription activity** | A `subscription_activity` row recording a dated action on a subscription. |
| **Sales opportunity** | A `sales_opportunity` record tracking a potential deal through `sales_opportunity_stage` rows. |
| **Stage** | A `sales_opportunity_stage` catalogue row with `default_probability` and `sequence_num`. |
| **Tracking code** | A `tracking_code` used to attribute response; unique per campaign / group / subgroup. |
| **Tracking-code order / visit** | A `tracking_code_order` (order attribution) / `tracking_code_visit` (visit) row. |
| **Terminal campaign** | A campaign whose `status_id` is in `MKTG_TERMINAL_STATUSES` (`MKTG_COMPLETED`, `MKTG_CANCELLED`). Read-only except closure (R-MKTG-IMM). |
| **Closure path** | Clause 8.1 `close_campaign` and Clause 8.2 `archive_campaign`, owned by the orchestrator. |
| **`approval_required`** | The turn-level flag every write must carry (`true`) per R-MKTG-000. |
| **`interrupt_on`** | The subset of tools that also need explicit human confirmation before execution. |
| **TODO-REVIEW** | A rule derived from OFBiz semantics that is not yet signed off by a domain expert. |
