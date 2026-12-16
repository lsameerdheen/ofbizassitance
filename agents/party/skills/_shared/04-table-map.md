---
skill_id: ofbiz-party.shared.table-map
parent_spec: OFBiz-PARTY-CS-1.0
clauses: [4.7]
role: shared
status: informative
---

# Clause 4.7 — Table & Operation Map

| Operation | Clause | Skill file | Primary tables |
|-----------|--------|-----------|----------------|
| Create party (person / organisation / group) | 5.1 | `05-party/05.1-party-create.md` | party, person, party_group |
| Manage party roles & classifications | 5.2 | `05-party/05.2-party-roles.md` | party_role, party_classification, party_identification |
| Manage contact mechanisms | 6.1 | `06-contact/06.1-contact-mech.md` | contact_mech, postal_address, telecom_number, email_address, party_contact_mech, party_contact_mech_purpose |
| Manage party relationships | 6.2 | `06-contact/06.2-party-relationship.md` | party_relationship |
| Vendor / supplier onboarding | 7.1 | `07-vendors/07.1-vendor-onboard.md` | party_role, supplier_product, vendor |
| Supplier rating & preference | 7.2 | `07-vendors/07.2-supplier-rating.md` | supplier_product, supplier_rating_type |
| Close / deactivate party | 8.1 | `08-closure/08.1-party-deactivate.md` | party_status, party_attribute |
| Archive party | 8.2 | `08-closure/08.2-party-archive.md` | party_status, party_attribute |

Read-only lookup tables: `party_identification_type`, `party_relationship_type`,
`party_classification_group`, `geo` (country / city), `party_type`. The table
catalogue is the source (`party.md`); the MCP party / catalog modules expose the
corresponding services listed in `assets/party-domain.md` §5.
