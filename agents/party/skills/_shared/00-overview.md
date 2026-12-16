---
skill_id: ofbiz-party.shared.overview
parent_spec: OFBiz-PARTY-CS-1.0
clauses: [1, 2]
role: shared
status: normative
---

# Party Domain Overview

## Domain Purpose

The Party domain manages the parties the ERP transacts with: people,
organisations and groups, the roles and classifications they carry, the contact
mechanisms used to reach them, the relationships between them, and the supplier
records used for procurement. The source document is a table catalogue only, so
all guard-rails are derived from OFBiz entity semantics and marked
`TODO-REVIEW`.

## Port Configuration

| Service | Port | Description |
|---------|------|-------------|
| Agent Server | 8094 | OFBiz Party agent |
| MCP Server | 8000 | FastMCP server; parties live at `/mcp/party`, supplier products at `/mcp/catalog`, lookups at `/mcp/common` |
| Frontend dev | 5173 | Vite UI |

## Routes

| Route | Owns | Skill file |
|-------|------|-----------|
| `party` | person / organisation / group, roles, classifications, identifications | `05-party/05.1-party-create.md` |
| `contact` | contact mechanisms, party relationships | `06-contact/06.1-contact-mech.md` |
| `vendors` | vendor / supplier onboarding, supplier rating and preference | `07-vendors/07.1-vendor-onboard.md` |
| `router` | cross-cutting policy / guard-rail reference | `SKILL.md` |

## Core Services

### Party (5.1, 5.2)
- `createPerson` / `createPartyGroup` — create a person / organisation
- `updatePerson` / `updatePartyGroup` — update a party
- `createPartyRole` — assign a role (`SUPPLIER`, `CUSTOMER`, …)
- `createPartyClassification` — assign a classification
- `createPartyIdentification` — record a tax id / other identification
- `get_party` — read party + roles + contacts + relationships

### Contact (6.1, 6.2)
- `createContactMech`, `createPostalAddress`, `createTelecomNumber`,
  `createEmailAddress` — create a mechanism
- `createPartyContactMech`, `createPartyContactMechPurpose` — attach it to a party
- `createPartyRelationship` — relate two parties
- `get_party_contacts` — read a party's contacts and relationships

### Vendors (7.1, 7.2)
- `createSupplierProduct` — link a supplier product (catalog module)
- `createVendor` — vendor manifest entry (catalog module)
- `updateSupplierProduct` — set `supplierRatingTypeId` / `supplierPrefOrderId`
- `createSupplierRatingType` — define a rating
- `get_supplier_profile` — read supplier products and ratings

### Closure (8.1, 8.2)
- `deactivate_party` — `setPartyStatus(PARTY_DISABLED)` + `DISABLED=Y` attribute
- `archive_party` — `setPartyStatus(PARTY_ARCHIVED)` + `ARCHIVED=Y` attribute

## Approval Gates

| Gate | Ops | Interrupt On |
|------|-----|--------------|
| writes | create_party, create_party_role, create_contact_mech, create_party_relationship, onboard_vendor, deactivate_party, archive_party | deactivate_party, archive_party, onboard_vendor |

## Rule IDs

- R-PARTY-001 … R-PARTY-005 — domain rules (all `TODO-REVIEW`)
- R-PARTY-IMM — a party in a terminal status is read-only
- R-PARTY-000 — every listed approval action requires `approval_required=true`
  (`TODO-REVIEW`; see `02-guard-rails.md` for the exact list)
