---
skill_id: ofbiz-party.shared.terms
parent_spec: OFBiz-PARTY-CS-1.0
clauses: [3]
role: shared
status: normative
---

# Clause 3 — Terms and Definitions

**3.1 `party`** — A `party` row. `party_type_id` selects the kind of party
(`PERSON`, `PARTY_GROUP`, `LEGAL_ORGANIZATION`, …). A party is exactly one of a
person (`person` row) or a group (`party_group` row) (R-PARTY-001).

**3.2 `person`** — A `person` row keyed by `party_id`, carrying `first_name`,
`last_name`, `middle_name`, `birth_date`, `gender`.

**3.3 `party group`** — A `party_group` row keyed by `party_id`, carrying
`group_name`, `annual_revenue`, `num_employees`, `ticker_symbol`.

**3.4 `party role`** — A `party_role` row attaching a `role_type_id`
(`SUPPLIER`, `BILL_FROM_VENDOR`, `CUSTOMER`, `BILL_TO_CUSTOMER`, …) to a party.
A role must exist before the party is used on an order / PO (R-PARTY-002).

**3.5 `party classification`** — A `party_classification` row attaching a
`party_classification_group_id` to a party (from/thru date scoped).

**3.6 `party identification`** — A `party_identification` row recording an
external identifier (tax id, DUNS, …) whose `party_identification_type_id` must
exist in `party_identification_type` (R-PARTY-005).

**3.7 `contact mechanism`** — A `contact_mech` row plus one of `postal_address`,
`telecom_number` or `email_address`. A `postal_address` needs `country_geo_id`
and `city` (R-PARTY-004).

**3.8 `party contact mechanism`** — A `party_contact_mech` row (and purpose row)
attaching a `contact_mech_id` to a party.

**3.9 `party relationship`** — A `party_relationship` row linking
`party_id_from` to `party_id_to` with a `party_relationship_type_id`. The graph
must stay acyclic and a party cannot relate to itself (R-PARTY-003).

**3.10 `vendor`** — A `vendor` row (catalog module) carrying a supplier manifest
(`manifest_company_name`). Onboarding a vendor requires the SUPPLIER role
(R-PARTY-002).

**3.11 `supplier product`** — A `supplier_product` row linking a `party_id`
(supplier) to a `product_id`, carrying `supplier_rating_type_id` and
`supplier_pref_order_id`.

**3.12 `supplier rating type`** — A `supplier_rating_type` row defining a rating
(e.g. `SUPPL_RATING_1`).

**3.13 `party status`** — The `party.status_id` value (`PARTY_ENABLED`,
`PARTY_DISABLED`, `PARTY_ARCHIVED`). A status in `PARTY_TERMINAL_STATUSES` is
terminal and read-only (R-PARTY-IMM, `TODO-REVIEW`).

**3.14 `party attribute`** — A `party_attribute` row. `DISABLED=Y` and
`ARCHIVED=Y` are the closure markers (Clauses 8.1 / 8.2).

**3.15 `terminal status`** — Any status in the configured
`PARTY_TERMINAL_STATUSES` set. The set is `TODO-REVIEW`: the domain document
states no terminal statuses.
