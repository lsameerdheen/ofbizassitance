---
name: ofbiz-party-domain
description: >
  OFBiz party domain skill set: party creation (person / organisation / group),
  party roles and classifications, party identifications, contact mechanisms
  (email / phone / postal address), party relationships, vendor / supplier
  onboarding and supplier rating, plus orchestrator-owned party deactivate /
  archive. Includes the R-PARTY guard-rails (all TODO-REVIEW) derived from OFBiz
  entity semantics.
---

# Party Domain Skills

## Overview

The Party domain manages the parties an ERP transacts with: people,
organisations and groups, the roles and classifications they carry, the contact
mechanisms used to reach them, the relationships between them, and the supplier
records used for procurement. The source document
(`docdev/party_domain.md` / `party.md`) is a **table catalogue only**: it states
no business rules, state machine or formulas, so every guard-rail below is
derived from OFBiz entity semantics and marked `TODO-REVIEW`.

### Ports

- **Port 8094** - Party agent (default)
- **Port 8000** - OFBiz MCP server, mounts `/mcp/party`, `/mcp/catalog` and
  `/mcp/common`

### Routes

| Route | Owns |
|-------|------|
| `party` | person / organisation / group, roles, classifications, identifications |
| `contact` | contact mechanisms, party relationships |
| `vendors` | vendor / supplier onboarding, supplier rating and preference |
| `router` | cross-cutting policy / guard-rail reference |

### Approval Required Ops

| # | Operation | Tool |
|---|-----------|------|
| 1 | create_party | `create_party` |
| 2 | create_party_role | `create_party_role` |
| 3 | create_contact_mech | `create_contact_mech` |
| 4 | create_party_relationship | `create_party_relationship` |
| 5 | onboard_vendor | `onboard_vendor` |
| 6 | deactivate_party | `deactivate_party` |
| 7 | archive_party | `archive_party` |

### Interrupt On Ops (`interrupt_on`)

| # | Tool | Reason |
|---|------|--------|
| 1 | `deactivate_party` | blocks the party from new orders / POs |
| 2 | `archive_party` | retires a party's records |
| 3 | `onboard_vendor` | creates a supplier relationship and supplier product |

---

## Guard-Rails and Scope

All skills in this domain are subject to `_shared/02-guard-rails.md`. Every rule
there is **TODO-REVIEW** because the domain document states none; they are
derived only from OFBiz entity constraints.

| Rule | Meaning |
|------|---------|
| **R-PARTY-001** | A party must be exactly one of person or group. |
| **R-PARTY-002** | A role (`SUPPLIER`, `CUSTOMER`, ...) must exist before the party is used on an order / PO. |
| **R-PARTY-003** | A `party_relationship` must not create a cycle. |
| **R-PARTY-004** | A `postal_address` needs `country_geo_id` and `city`. |
| **R-PARTY-005** | A `party_identification` type must exist in `party_identification_type`. |
| **R-PARTY-IMM** | A party in a terminal status (`PARTY_DISABLED`, `PARTY_ARCHIVED`) is read-only except via reversal. |
| **R-PARTY-000** | Every listed approval action requires `approval_required=true`; the `interrupt_on` subset also needs explicit human confirmation. |

---

## Subskills Structure

### Party Clause: 05-party/

- `05.1-party-create.md` - create a person / organisation / group; read a party
  with its roles, contacts and relationships.
- `05.2-party-roles.md` - manage roles, classifications and identifications.

### Contact Clause: 06-contact/

- `06.1-contact-mech.md` - create and attach email / phone / postal contact
  mechanisms with a purpose (R-PARTY-004).
- `06.2-party-relationship.md` - create party relationships (R-PARTY-003).

### Vendor Clause: 07-vendors/

- `07.1-vendor-onboard.md` - onboard a vendor / supplier and link a supplier
  product (R-PARTY-002).
- `07.2-supplier-rating.md` - rate a supplier and set its preference.

### Closure Clause: 08-closure/ (orchestrator-owned)

- `08.1-party-deactivate.md` - deactivate a party.
- `08.2-party-archive.md` - archive a party's records.

---

## Service Substitutions

The domain document lists services that the **generated party / catalog MCP
modules do not expose**. Each substitution is repeated in the relevant clause
and in `assets/party-domain.md`.

| Original Service | Workaround | Notes |
|------------------|------------|-------|
| `createParty` / `updateParty` | `createPerson` / `createPartyGroup` / `updatePerson` / `updatePartyGroup` | No generic party service; dispatch on party type (R-PARTY-001) |
| `addPartyRole` | `createPartyRole(partyId, roleTypeId)` | Real OFBiz service |
| `createPartyStatus` | `setPartyStatus(partyId, statusDate, statusId)` | Writes status + history row |
| `createSupplierPrefOrder` | `updateSupplierProduct(supplierPrefOrderId)` | Preference and rating are `SupplierProduct` columns |
| `createSupplierRating` | `updateSupplierProduct(supplierRatingTypeId)` | No separate rating service |

---

## State Machine

The domain document defines **no state machine**. The party status catalogue and
its terminal set are `TODO-REVIEW` in `_shared/02-guard-rails.md` 4.2; the agent
accepts `PARTY_ENABLED`, `PARTY_DISABLED` and `PARTY_ARCHIVED` and refuses to
write to a party in a configured terminal status (R-PARTY-IMM).

Closure is tracked with both the party status and an attribute marker:

```
PARTY_ENABLED -> deactivate_party -> PARTY_DISABLED (+ DISABLED=Y)
              -> archive_party    -> PARTY_ARCHIVED (+ ARCHIVED=Y)
```

---

## Formula Definitions

The domain document states **no formulas** (`_shared/03-formulas.md` is
`TODO-REVIEW`). The tool layer performs no numeric computation; it only resolves
a party type (`resolve_party_type`) and tests a relationship graph for cycles
(`would_create_cycle`).

---

## Skill Dependencies

- **Shared subskills**: `_shared/00-overview` ... `_shared/05-compliance`
- **Tools**: `tools/ofbiz_tools.py` (party / contact / vendor / closure groups)
- **Memory**: `memorycompress.py` for ID compression (party, contact mechanism,
  relationship, vendor)

---

## Testing

Test suites are located in `skills/testing/ofbiz-party/`:

```powershell
py -3 -m pytest skills/testing/ofbiz-party -v
```

The suite is created but has **not** been executed; see
`agents/party/GENERATION_REPORT.md`.
