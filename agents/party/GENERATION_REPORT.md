# Party Domain Agent — Generation Report

Source document: `docdev/party_domain.md` (**table catalogue only** — no
business rules, state machine or formulas)
Reference table catalogue: `ofbiz-knowledge/domains/party.md`
Blueprint: `agents/purchaseorder/` (P2P) for the tree; `agents/facility_inventory/`
for the completed report/test shape
Generated: 2026-12-12
Port: **8094**

---

## 1. Reconciliation note (Phase A)

| Doc requirement | Implementation | Match |
|-----------------|----------------|-------|
| Port 8094, `/auth` `/refresh` `/chat` `/healthz` | `server.py`, `config.py` (`PORT` default 8094) | ✅ |
| `LoadBalancedAgentPool` + LangGraph auth/chat machine | `agentworkflow.py` (`AGENT_POOL_SIZE`) | ✅ |
| Routes: party, contact, vendors, router | `systemonedecition.py` `_SKILL_FOR` | ✅ |
| 3 subagents + orchestrator-owned 8.1 / 8.2 | `agent.py` + `subagents/` + `CLOSURE_TOOLS` | ✅ |
| `decide()` / `verify()` separation | `systemonedecition.py` | ✅ |
| Skills tree exactly as documented | `skills/` (see §2) | ✅ |
| Thread key `user:<user_id>:party` | `agentworkflow.py` | ✅ |
| Qdrant collection `ofbiz_party_memories` | `config.py`, `.env.example` | ✅ |
| `interrupt_on`: `deactivate_party`, `archive_party`, `onboard_vendor` | `agent.py` | ✅ |
| `approval_required`: `create_party`, `create_party_role`, `create_contact_mech`, `create_party_relationship`, `onboard_vendor`, `deactivate_party`, `archive_party` | `systemonedecition.py` `_APPROVAL_ACTIONS` | ✅ |
| MCP mounts `/mcp/party`, `/mcp/catalog`, `/mcp/common` | `tools/ofbiz_tools.py`, `config.py` | ✅ |
| `PARTY_TERMINAL_STATUSES` (R-PARTY-IMM) | `.env.example`, tools, `systemonedecition.py` | ✅ (TODO-REVIEW) |
| Guard-rails R-PARTY-001 … R-PARTY-005, R-PARTY-IMM, R-PARTY-000 | `skills/_shared/02-guard-rails.md`, tools, `verify()` | ✅ (all TODO-REVIEW except IMM/000) |
| No invented state machine | deactivate / archive via `setPartyStatus` + `PARTY_ATTRIBUTE` markers | ✅ |
| Frontend switch to `:8094` | `ofbiz-agent-frontend/src/ofbiz_agent_chat.tsx` | ✅ |

### TODO-REVIEW list

The source document is a table catalogue only. Every `R-PARTY-*` rule is derived
from OFBiz entity semantics and marked `TODO-REVIEW` in
`skills/_shared/02-guard-rails.md`:

- **R-PARTY-001** — a party has exactly one of `person` or `party_group` (or is
  a `party_type` group).
- **R-PARTY-002** — a `party_role` (`SUPPLIER`, `BILL_FROM_VENDOR`, `CUSTOMER`,
  `BILL_TO_CUSTOMER`) exists before the party is used on an order / PO.
- **R-PARTY-003** — a `party_relationship` must not create a cycle.
- **R-PARTY-004** — a `postal_address` must have `country_geo_id` and `city`.
- **R-PARTY-005** — a `party_identification` type must come from
  `party_identification_type`.
- **R-PARTY-IMM** — a party in `PARTY_DISABLED` / `PARTY_ARCHIVED` is read-only
  except via reversal / closure (common).
- **R-PARTY-000** — every listed approval action requires
  `approval_required=true` (common).

No formula is stated by the document; only structural helpers (H-1 … H-3) are
defined in `skills/_shared/03-formulas.md`.

---

## 2. Files generated

```
agents/party/
├── .env.example                        PORT=8094, PARTY_TERMINAL_STATUSES
├── Dockerfile_party                    python server.py, EXPOSE 8094, /healthz check
├── README.md
├── GENERATION_REPORT.md                ← this file
├── config.py
├── server.py
├── agentworkflow.py
├── agent_builder.py
├── memorycompress.py                   party / contact / relationship / vendor IDs
├── systemoneconnect.py
├── systemonedecition.py                decide() / verify() / closure_plan()
├── partyskills.py                      PartySkillMiddleware
├── agent.py                            orchestrator + closure gate/tools
├── subagents/
│   ├── __init__.py
│   ├── _factory.py                     SUPER/SIMPLE models + skill middleware
│   ├── _common.py                      per-subagent prompts + JSON contract
│   ├── party_agent.py
│   ├── contact_agent.py
│   └── vendor_agent.py
├── tools/
│   ├── __init__.py
│   └── ofbiz_tools.py                  party / contact / vendor / closure tools
└── skills/
    ├── SKILL.md, README.md, MANIFEST.yaml
    ├── assets/party-domain.md
    ├── _shared/00-overview … 05-compliance
    ├── 05-party/05.1-party-create.md, 05.2-party-roles.md
    ├── 06-contact/06.1-contact-mech.md, 06.2-party-relationship.md
    ├── 07-vendors/07.1-vendor-onboard.md, 07.2-supplier-rating.md
    └── 08-closure/08.1-party-deactivate.md, 08.2-party-archive.md

skills/testing/ofbiz-party/
├── SKILL.md
├── run.ps1 / run.sh
└── tests/
    ├── conftest.py, support.py, run.py, __init__.py
    ├── test_routing.py
    ├── test_verify.py
    ├── test_skills.py
    ├── test_memory.py
    ├── test_tools.py
    ├── test_scenarios.py
    └── test_live_scenarios.py          gated: RUN_AGENT_EVALS=1
```

---

## 3. Service verification

Every service string the tools call targets `/mcp/party` (plus `/mcp/catalog`
for vendor writes and `/mcp/common` for `performFind`). Verified against
`ofbiz-mcp/src/apiserver/ofbiz_mcp/tools/party.py` and `catalog.py`:

`createPerson`, `createPartyGroup`, `updatePerson`, `updatePartyGroup`,
`createPartyRole`, `createPartyClassification`, `createPartyIdentification`,
`createContactMech`, `createPostalAddress`, `createTelecomNumber`,
`createEmailAddress`, `createPartyContactMech`,
`createPartyContactMechPurpose`, `createPartyRelationship`,
`createSupplierRatingType`, `createPartyAttribute`, `setPartyStatus`,
`performFindParty` (party); `createVendor`, `createSupplierProduct`,
`updateSupplierProduct` (catalog); `performFind` (common).

### Service substitutions (documented in `skills/assets/party-domain.md`)

| Documented | Finding | Resolution |
|------------|---------|------------|
| `createParty` | **not exposed** by the generated party MCP module | Dispatch to `createPerson` / `createPartyGroup` on the resolved party type (R-PARTY-001). |
| `updateParty` | **not exposed** | Dispatch to `updatePerson` / `updatePartyGroup`. |
| `createPartyStatus` | **not exposed** | `setPartyStatus(partyId, statusDate, statusId)` writes the status and its history row. |
| `addPartyRole` | **not exposed** | `createPartyRole(partyId, roleTypeId)` is the real service. |
| `createSupplierPrefOrder` | **not exposed**; preference is a `SupplierProduct` column | `updateSupplierProduct(supplierPrefOrderId=…)` / `createSupplierProduct(supplierPrefOrderId=…)`. |
| Supplier-product writes | Only exposed on `/mcp/catalog` | Documented cross-domain write exception (approved, see D-2). |
| `createSupplierProduct` / `createSupplierRatingType` | Split across catalog and party modules | Tools call the correct mount per service. |
| `createPartyRelationshipType` | Present but not wrapped as a first-class tool | Relationship types are resolved read-only. |

---

## 4. Deviations from the blueprint / doc

| # | Deviation | Reason |
|---|-----------|--------|
| D-1 | `interrupt_on` = `deactivate_party`, `archive_party`, `onboard_vendor`; `approval_required` = the 7 tools named in the doc. R-PARTY-000 is worded as "every **listed approval action**" rather than "every write". | The doc's explicit approval list and `interrupt_on` set are authoritative; making every write interruptible would add triggers the doc does not list. Approved by the user at the Phase A gate. |
| D-2 | Vendor writes (`createVendor`, `createSupplierProduct`, `updateSupplierProduct`) target `/mcp/catalog`, not `/mcp/party`. | The doc lists those services under `party / product`; the generated modules expose them only on the catalog mount. Recorded as a cross-domain write exception and approved at the Phase A gate. |
| D-3 | `PARTY_TERMINAL_STATUSES` is a configuration key with a `TODO-REVIEW` default set (`PARTY_DISABLED,PARTY_ARCHIVED`). | R-PARTY-IMM names terminal states but the doc attaches no status catalogue; the key makes the set explicit and reviewable. |
| D-4 | A recognised group sub-type (`COMPANY`, `DIVISION`, ...) is preserved on `createPartyGroup` instead of collapsing to `PARTY_GROUP`. | R-PARTY-001 allows a `party_type` group; preserving the sub-type keeps the created row faithful to the request. |
| D-5 | `tools/ofbiz_tools.py` does **not** connect to MCP at import; each tool opens a short-lived `fastmcp.Client`. | Avoids blocking import and keeps the module importable in tests. |
| D-6 | `memorycompress.py` is rebranded to party / contact / relationship / vendor IDs (`PARTY|PTY`, `CM|CONTACT`, `REL|RELATIONSHIP`, `VENDOR|SUP`). | The blueprint's P2P and shipment prefixes do not occur in this domain. |
| D-7 | Clauses 8.1 / 8.2 are executed by an orchestrator-owned path (`closure_plan` → `_closure_gate` → `deactivate_party` / `archive_party`), parsing the `partyId` and requiring an explicit confirmation. | The doc assigns closure to the orchestrator and no subagent owns closure tools. |
| D-8 | `verify()` is a **structural** reply verifier over R-PARTY-001 … R-PARTY-005 and Clauses 8.1 / 8.2; the hard guard-rails live in the tool layer. | Matches the P2P / facility_inventory pattern — the tool owns the database row. |
| D-9 | `get_party`, `get_party_contacts` and `get_supplier_profile` are read-only tools added beyond the verb list. | The doc lists `performFind` for lookup; these tools wrap the common reads and keep the subagents from inventing IDs. |

Files outside `agents/party/`: the test skill (`skills/testing/ofbiz-party/`)
and the frontend domain switch (§7). `agents/orders/` and
`agents/purchaseorder/` are untouched.

---

## 5. Guard-rail coverage

| Rule | Enforced in tools | Enforced in `verify()` | Test written |
|------|-------------------|------------------------|--------------|
| R-PARTY-001 exactly one party kind | `resolve_party_type`, `create_party`, `update_party`, `create_party_relationship` | `party` intent | ✅ |
| R-PARTY-002 SUPPLIER role before use | `_ensure_party_role`, `onboard_vendor` | `vendor` intent (`has_supplier_role`) | ✅ |
| R-PARTY-003 no relationship cycle | `create_party_relationship`, `would_create_cycle` | `party_relationship` intent | ✅ |
| R-PARTY-004 postal address needs country + city | `create_contact_mech` | `contact_mech` intent | ✅ |
| R-PARTY-005 identification type in catalogue | `_require_identification_type`, `create_party_identification` | `party_identification` intent | ✅ |
| R-PARTY-IMM terminal party is read-only | `_require_mutable_party` | archived / terminal reply guards | ✅ |
| R-PARTY-000 listed writes need approval | `systemonedecition._APPROVAL_ACTIONS` (consumed by `agent.py`) | — | ✅ |
| Clause 8.1 deactivate | `deactivate_party` | `party_deactivate` intent | ✅ |
| Clause 8.2 archive requires deactivation | `archive_party` | `party_archive` intent | ✅ |

Route tables, the approval set and `_SKILL_FOR` / `_CLOSURE_SKILL` paths are
covered by `test_routing.py` / `test_skills.py` / `test_tools.py`.

---

## 6. Test result

The suite was **created but not executed** in this session (per the run
instruction for generation). Command to run:

```
py -3 -m pytest skills/testing/ofbiz-party -q
```

`test_live_scenarios.py` skips at collection unless `RUN_AGENT_EVALS=1` and the
live Redis/Qdrant/LiteLLM/OFBiz stack is up (ToolCorrectness ≥ 0.9,
TaskCompletion ≥ 0.85). Offline scenarios use deterministic metrics — no judge
model, no network.

---

## 7. Frontend switch

Location: `ofbiz-agent-frontend/src/ofbiz_agent_chat.tsx`. Added
`party: { label: 'Party', port: 8094 }` to `AGENT_DOMAINS` and
`QUICK_PROMPTS_BY_DOMAIN.party` (**Create Party**, **Add Contact**,
**Onboard Vendor**, **Deactivate Party**). `config.test.js` was extended to
assert the new entry, the `:8094` URLs and the prompts.

**Pre-existing gap (not introduced here):** the checked-in
`ofbiz_agent_chat.tsx` is a domain-registry stub. It does not export
`DEFAULT_CONFIG`, `urlsForDomain`, `quickPromptsFor`, `ACCOUNTING_QUICK_PROMPTS`
or `MOCK_BOT_RESPONSES`, which `config.test.js` imports, and `App.jsx` expects a
default component export. The full UI currently exists only in
`dist/assets/index-*.js`. The party entry follows the same pattern as the
earlier `facility_inventory` entry; restoring the full component is a separate
frontend task.

---

## 8. Open items

1. Run the offline suite once
   (`py -3 -m pytest skills/testing/ofbiz-party`) and record the pass/skip
   counts here.
2. Live DeepEval run once the stack is up (`RUN_AGENT_EVALS=1`).
3. Confirm the `PARTY_TERMINAL_STATUSES` set and the R-PARTY-001 … R-PARTY-005
   semantics with OFBiz ops (all `TODO-REVIEW`).
4. Revisit the `/mcp/catalog` vendor-write exception if the party MCP module
   later exposes the supplier-product services.
