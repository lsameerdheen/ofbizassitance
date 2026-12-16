---
skill_id: ofbiz-party.shared.compliance
parent_spec: OFBiz-PARTY-CS-1.0
clauses: [8]
role: shared
status: normative
---

# Clause 8 — Compliance, Audit and Segregation of Duties

## 8.1 — Evidence retention

**8.1.1** Every state-changing skill SHALL leave retrievable evidence:

- the returned identifier (`party_id`, `contact_mech_id`,
  `party_relationship_type_id`, `product_id`, `supplier_rating_type_id`);
- the values acted on (party type, role, address country/city, supplier product);
- the applied rule identifiers (e.g. `R-PARTY-003`).

**8.1.2** Evidence SHALL be JSON-serialisable and reproducible from OFBiz tables
without relying on chat history.

**8.1.3** A role assignment, contact creation, relationship, vendor onboarding,
deactivate or archive SHALL additionally record the human confirmation and the
stated reason.

**8.1.4** `party_status` history rows are the audit history for every party
status change; a status change without a history row SHOULD be treated as
incomplete.

## 8.2 — Segregation of duties

**8.2.1** Vendor onboarding (Clause 7.1) and supplier-rating update (Clause 7.2)
SHOULD be performed by different user logins.

**8.2.2** Vendor onboarding (Clause 7.1) SHALL require explicit human
confirmation (`interrupt_on`).

**8.2.3** Deactivate (Clause 8.1) and archive (Clause 8.2) SHALL each require
explicit human confirmation.

## 8.3 — Personal data (PII)

**8.3.1** Party records are personal data. Contact mechanisms, postal addresses
and identifications SHALL be redacted in logs and in the memory projection
(`./memory/<thread_id>.md`); only identifiers and statuses SHALL be retained.

**8.3.2** The marketing consent flag `party_contact_mech.allow_solicitation`
SHALL NEVER be defaulted to `Y`; it is only set when the requester states consent
(see the marketing domain for the consent workflow).

**8.3.3** A party identification value (tax id, DUNS, national id) SHALL be
treated as sensitive and masked to its last four characters in any user-facing
echo outside the direct reply.

## 8.4 — No financial settlement

**8.4.1** No clause in this specification posts to the GL, creates an invoice or
settles a payment. Supplier invoices and payment terms are owned by accounting.
