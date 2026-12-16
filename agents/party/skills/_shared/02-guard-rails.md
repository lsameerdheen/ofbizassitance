---
skill_id: ofbiz-party.shared.guard-rails
parent_spec: OFBiz-PARTY-CS-1.0
clauses: [4.1, 4.2, 4.3, 4.4]
role: shared
status: normative
---

# Clause 4 — General Requirements (Guard-Rails)

> **TODO-REVIEW** — `party_domain.md` is a table catalogue and states no
> business rules. Every rule in this file is **derived from OFBiz entity
> semantics** and MUST be signed off by a domain expert before it is treated as
> normative. The rule identifiers are stable; the semantics are provisional.

## 4.1 — Service invocation

**4.1.1** Every state-changing skill SHALL be executed within a database
transaction (**[TX]**).

**4.1.2** Operations SHOULD be performed through OFBiz services
(`createPerson`, `createPartyGroup`, `updatePerson`, `updatePartyGroup`,
`createPartyRole`, `createPartyClassification`, `createPartyIdentification`,
`createContactMech`, `createPostalAddress`, `createTelecomNumber`,
`createEmailAddress`, `createPartyContactMech`, `createPartyContactMechPurpose`,
`createPartyRelationship`, `createSupplierProduct`, `updateSupplierProduct`,
`createSupplierRatingType`, `setPartyStatus`, …) so that party and audit
side-effects are triggered.

**4.1.3** Direct writes SHALL be reserved for cases where no service equivalent
exists (closure attribute markers) and MUST use the documented markers.

**4.1.4** The agent SHALL NOT fabricate an identifier. Every `party_id`,
`contact_mech_id`, `party_relationship_type_id`, `party_classification_group_id`,
`party_identification_type_id`, `product_id`, `supplier_rating_type_id` used in a
state-changing call MUST come from the user, from memory, or from a prior read in
the same turn.

**4.1.5** All structural checks (party type, relationship cycle, postal-address
completeness) SHALL be computed by the tool layer, never by the language model.

**4.1.6** There is no generic `createParty` / `updateParty` service exposed by the
generated party MCP module: party creation SHALL dispatch to `createPerson` or
`createPartyGroup` based on the party type (R-PARTY-001).

**4.1.7** `addPartyRole` is not exposed: a role SHALL be written with
`createPartyRole(partyId, roleTypeId)`. `createPartyStatus` is not exposed: a
status change SHALL be `setPartyStatus(partyId, statusDate, statusId)`.

**4.1.8** `createSupplierPrefOrder` is not exposed: preference and rating SHALL be
written as `supplier_product.supplier_pref_order_id` /
`supplier_product.supplier_rating_type_id` via `updateSupplierProduct`.

## 4.2 — Party status (TODO-REVIEW)

The domain document defines **no** status machine. The agent accepts the
standard `PARTY_*` set below and treats the configured subset as terminal.

```
PARTY_ENABLED ──► deactivate_party ──► PARTY_DISABLED
      │                                      │
      └──────────► archive_party ────────────┴──► PARTY_ARCHIVED (terminal)
```

**4.2.1** A status SHALL be one of `PARTY_ENABLED`, `PARTY_DISABLED`,
`PARTY_ARCHIVED`; an unknown status SHALL be rejected. The set is
`TODO-REVIEW`.

**4.2.2** A status in `PARTY_TERMINAL_STATUSES` is terminal and read-only: a
party SHALL NOT move out of it (R-PARTY-IMM). The terminal set is `TODO-REVIEW`;
`PARTY_TERMINAL_STATUSES` is the configuration key.

**4.2.3** A transition not expressible in the catalogue SHALL be rejected rather
than guessed.

## 4.3 — Closure markers (normative)

**4.3.1** Deactivate and archive SHALL use `party_attribute` rows `DISABLED=Y`
and `ARCHIVED=Y` in addition to the party status, because there is no OFBiz party
close/archive service.

**4.3.2** A party SHALL only be archived when it is deactivated first (or an
explicit `DISABLED=Y` marker is present).

**4.3.3** An archived party is read-only: writes to it SHALL be rejected except a
reversal (R-PARTY-IMM).

## 4.4 — Business rules (normative, all TODO-REVIEW)

| Clause | Rule |
|--------|------|
| **4.4.1 (R-PARTY-001)** | A `party` SHALL have exactly one of `person` or `party_group` (or be a `party_type` group). |
| **4.4.2 (R-PARTY-002)** | A `party_role` (`SUPPLIER`, `BILL_FROM_VENDOR`, `CUSTOMER`, `BILL_TO_CUSTOMER`) SHALL exist before the party is used on an order / PO. |
| **4.4.3 (R-PARTY-003)** | A `party_relationship` SHALL NOT create a cycle, and `party_id_from` ≠ `party_id_to`. |
| **4.4.4 (R-PARTY-004)** | A `postal_address` SHALL have `country_geo_id` and `city`. |
| **4.4.5 (R-PARTY-005)** | A `party_identification` type SHALL exist in `party_identification_type`. |
| **4.4.6 (R-PARTY-IMM)** | A party in a terminal status (`PARTY_DISABLED`, `PARTY_ARCHIVED`) is read-only except via reversal. |
| **4.4.7 (R-PARTY-000)** | Every listed approval action (`create_party`, `create_party_role`, `create_contact_mech`, `create_party_relationship`, `onboard_vendor`, `deactivate_party`, `archive_party`) SHALL carry `approval_required=true`; the `interrupt_on` subset (`deactivate_party`, `archive_party`, `onboard_vendor`) also requires explicit human confirmation before execution. `TODO-REVIEW`. |

## 4.5 — Segregation of duties (normative)

**4.5.1** Vendor onboarding (Clause 7.1) and supplier-rating update (Clause 7.2)
SHOULD use different user logins.

**4.5.2** Party creation (Clause 5.1) and role assignment (Clause 5.2) SHOULD be
separable.

**4.5.3** Deactivate (Clause 8.1) and archive (Clause 8.2) SHALL each require
explicit human confirmation (`interrupt_on`).
