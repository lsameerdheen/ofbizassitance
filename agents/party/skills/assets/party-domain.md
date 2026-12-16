# OFBiz party domain - distilled reference

Source: `docdev/party_domain.md` and the table catalogue
`ofbiz-knowledge/domains/party.md` (parties, people, organisations, roles,
contact mechanisms, addresses, customers, suppliers). **The source is a table
catalogue only** - it states no business operations, state machine, formulas or
rules. Everything marked `TODO-REVIEW` is derived from OFBiz entity semantics
and must be signed off by a domain expert before it is treated as normative.

## 1. Business operations

| # | Clause | Operation | Tables | Subagent |
|---|--------|-----------|--------|----------|
| 1 | 5.1 | Create party (person / organisation / group) | `party`, `person`, `party_group` | party |
| 2 | 5.2 | Manage party roles & classifications | `party_role`, `party_classification` | party |
| 3 | 6.1 | Manage contact mechanisms (email / phone / address) | `contact_mech`, `postal_address`, `telecom_number`, `email_address`, `party_contact_mech` | contact |
| 4 | 6.2 | Manage party relationships | `party_relationship` | contact |
| 5 | 7.1 | Vendor / supplier onboarding | `party_role`, `supplier_product`, `vendor` | vendors |
| 6 | 7.2 | Supplier rating & preference | `supplier_product`, `supplier_rating_type` | vendors |
| 7 | 8.1 | Close / deactivate party | `party_status`, `party_attribute` | orchestrator |
| 8 | 8.2 | Archive party | `party_status`, `party_attribute` | orchestrator |

Additional read-only tables used for lookups: `party_identification`,
`party_identification_type`, `party_relationship_type`, `party_contact_mech_purpose`.

## 2. Routes and skills

| Route | `_SKILL_FOR` |
|-------|--------------|
| `party` | `skills/05-party/05.1-party-create.md` |
| `contact` | `skills/06-contact/06.1-contact-mech.md` |
| `vendors` | `skills/07-vendors/07.1-vendor-onboard.md` |
| `router` | `skills/SKILL.md` |

Clauses 8.1 / 8.2 are orchestrator-owned and map to
`skills/08-closure/08.1-party-deactivate.md` and
`skills/08-closure/08.2-party-archive.md`.

## 3. Approval / interrupt triggers

`approval_required` is true for `create_party`, `create_party_role`,
`create_contact_mech`, `create_party_relationship`, `onboard_vendor`,
`deactivate_party`, `archive_party`. `interrupt_on` (human confirmation) covers
`deactivate_party`, `archive_party`, `onboard_vendor`.

## 4. Guard-rails (all TODO-REVIEW unless marked common)

| Rule | Meaning | Source |
|------|---------|--------|
| R-PARTY-001 | A party must have exactly one of person or party_group (or be a party_type group). | `TODO-REVIEW` |
| R-PARTY-002 | A `party_role` (`SUPPLIER`, `BILL_FROM_VENDOR`, `CUSTOMER`, `BILL_TO_CUSTOMER`) must exist before the party is used on an order / PO. | `TODO-REVIEW` (mirrors P2P R-P2P-009) |
| R-PARTY-003 | `party_relationship` must not create a cycle. | `TODO-REVIEW` |
| R-PARTY-004 | `postal_address` must have `country_geo_id` and `city`. | `TODO-REVIEW` |
| R-PARTY-005 | `party_identification` type must be from `party_identification_type`. | `TODO-REVIEW` |
| R-PARTY-IMM | `party_status` in terminal states (`PARTY_DISABLED`, `PARTY_ARCHIVED`) is read-only except via reversal. | common |
| R-PARTY-000 | Every listed approval action (7 tools) requires `approval_required=true`; the `interrupt_on` subset also needs explicit human confirmation. | common (`TODO-REVIEW` wording) |

## 5. OFBiz services used and service substitutions

| Operation | Doc service(s) | Implemented service(s) / workaround |
|-----------|----------------|-------------------------------------|
| Party | `createParty`, `createPerson`, `createPartyGroup`, `updateParty`, `createPartyStatus` | `createPerson` / `createPartyGroup` / `updatePerson` / `updatePartyGroup`; the generic `createParty` / `updateParty` services are **not exposed** by the generated party MCP module, so `create_party` / `update_party` dispatch on the party type (R-PARTY-001). |
| Party status | `createPartyStatus` | **not exposed**; `setPartyStatus(partyId, statusDate, statusId)` writes the status and its history row (Clauses 8.1 / 8.2). |
| Roles | `addPartyRole`, `createPartyClassification` | **`addPartyRole` is not exposed**; `createPartyRole(partyId, roleTypeId)` is the real service. `createPartyClassification` is used directly. |
| Identification | `createPartyIdentification` (catalogue) | `createPartyIdentification(partyId, partyIdentificationTypeId, idValue)` after checking `PartyIdentificationType` (R-PARTY-005). |
| Contact | `createContactMech`, `createPostalAddress`, `createTelecomNumber`, `createEmailAddress`, `createPartyContactMech` | All present in the party module; the tool also writes `createPartyContactMechPurpose` when a purpose is supplied. |
| Relationship | `createPartyRelationship`, `createPartyRelationshipType` | `createPartyRelationship` present; `createPartyRelationshipType` present but not wrapped by a first-class tool. The tool enforces acyclicity (R-PARTY-003). |
| Vendor | `createSupplierProduct`, `createSupplierPrefOrder`, `createSupplierRatingType` | `createSupplierProduct` lives in the **catalog** module; `createSupplierRatingType` lives in the party module. **`createSupplierPrefOrder` is not exposed**: preference order and rating are columns on `SupplierProduct` (`supplierPrefOrderId`, `supplierRatingTypeId`) updated with `updateSupplierProduct`. |
| Vendor manifest | `createVendor` (catalogue) | `createVendor(partyId, manifestCompanyName, ...)` lives in the **catalog** module and is optional on onboarding. |
| Lookup | `performFind` | `/mcp/common` `performFind`; `performFindParty` is also used to resolve a generated party ID. |

## 6. Environment

| Key | Default | Notes |
|-----|---------|-------|
| `PORT` | 8094 | Party agent HTTP port |
| `AGENT_POOL_SIZE` | 1 | `LoadBalancedAgentPool` size |
| `REDIS_URL` / `QDRANT_URL` / `MCP_BASE_URL` | - | required at import |
| `QDRANT_COLLECTION` | `ofbiz_party_memories` | long-term store |
| `PARTY_TERMINAL_STATUSES` | `PARTY_DISABLED,PARTY_ARCHIVED` | R-PARTY-IMM terminal set (`TODO-REVIEW`) |
| `MCP_SERVER_URL` | `http://localhost:8000/mcp` | harness tools (auth / health) |

## 7. Compliance notes

Party data is personal data (PII). Contact mechanisms, postal addresses and
identifications must be redacted in logs and memory projections; the marketing
consent flag on `party_contact_mech` (`allowSolicitation`) must never be
defaulted to `Y`. See `_shared/05-compliance.md`.
