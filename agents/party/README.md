# OFBiz Party Domain Agent

Sibling of `agents/orders` (O2C) and `agents/purchaseorder` (P2P). Same runtime
shape — FastAPI surface, load-balanced worker pool, Redis short-term
checkpointer, Qdrant long-term store, Deep Agents subagents, and an OFBiz MCP
tool layer — but scoped to the **party** domain: people, organisations, roles,
contact mechanisms, relationships and suppliers.

```
ofbiz-agent-frontend ─► agents/party (FastAPI + LangGraph/Deep Agents)
                              │
                              ├─ tools/ofbiz_tools.py ─► ofbiz-mcp ─► OFBiz ERP
                              └─ skills/ (party clause specification)
```

## Lifecycle covered

| Clause | Operation | Subagent |
|--------|-----------|----------|
| 5.1 / 5.2 | Create party (person / organisation / group), roles & classifications | `party` |
| 6.1 / 6.2 | Contact mechanisms (email / phone / address), party relationships | `contact` |
| 7.1 / 7.2 | Vendor / supplier onboarding, supplier rating & preference | `vendors` |
| 8.1 / 8.2 | Close / deactivate party, archive party | orchestrator |

The source (`docdev/party_domain.md` / `party.md`) is a **table catalogue only**:
it states no business rules, state machine or formulas. Every `R-PARTY-*` rule
is derived from OFBiz entity semantics and marked `TODO-REVIEW` until a domain
expert signs it off.

## Layout

```
agents/party/
├── server.py                # FastAPI: /auth /refresh /chat /healthz
├── agentworkflow.py         # auth/chat LangGraph + load-balanced agent pool
├── agent.py                 # orchestrator: route → subagent packet → verify
├── config.py                # env-driven settings
├── systemoneconnect.py      # Jev client
├── systemonedecition.py     # party routing policy, RouteDecision, verify()
├── memorycompress.py        # digest compression + memory tiers
├── partyskills.py           # PartySkillMiddleware (skill loader)
├── agent_builder.py         # Redis checkpointer + Qdrant store
├── subagents/               # party, contact, vendors
├── tools/ofbiz_tools.py     # party tool groups over the OFBiz MCP server
├── skills/                  # party clause specification
│   ├── SKILL.md
│   ├── README.md
│   ├── MANIFEST.yaml
│   ├── assets/party-domain.md
│   ├── _shared/             # 00-overview … 05-compliance
│   ├── 05-party/
│   ├── 06-contact/
│   ├── 07-vendors/
│   └── 08-closure/
├── Dockerfile_party
└── .env.example
```

## Running

```powershell
# from agents/party
py -3 server.py                 # PORT defaults to 8094
```

The OFBiz MCP server must be reachable; set `MCP_BASE_URL`
(default `http://localhost:8000`, tools are mounted at `/mcp/<domain>`).
Set `REDIS_URL`, `QDRANT_URL` and `MCP_BASE_URL` — `config.py` raises at import
without them.

## Ports

| Component | Default |
|-----------|---------|
| This agent | **8094** (`PORT`) |
| O2C agent | 8089 |
| OFBiz MCP server | 8000 (`/mcp/party`, `/mcp/catalog`, `/mcp/common`) |
| Frontend dev | 5173 |

Always set `MCP_BASE_URL` explicitly end-to-end. Vendor writes
(`createVendor`, `createSupplierProduct`, `updateSupplierProduct`) use
`/mcp/catalog`; party, contact and relationship writes use `/mcp/party`;
lookups use `/mcp/common` (`performFind`) and `/mcp/party`
(`performFindParty`).

## API

| Route | Purpose |
|-------|---------|
| `POST /auth` | Exchange the OFBiz basic token for access/refresh tokens |
| `POST /refresh` | Refresh an expired access token |
| `POST /chat` | Run one party turn through the orchestrator pool |
| `GET /healthz` | Liveness probe |

`/chat` body: `{ "user_id": "...", "message": "...", "session_id": null }`
with `ofbiztoken` / `refreshtoken` headers. Thread key is `user:<user_id>:party`;
the Qdrant collection is `ofbiz_party_memories`.

## Guard-rails (R-PARTY)

See `skills/_shared/02-guard-rails.md`. Summary (all `TODO-REVIEW` except the
two `common` rows):

| Rule | Meaning |
|------|---------|
| R-PARTY-001 | A party has exactly one of `person` or `party_group` (or a `party_type` group) |
| R-PARTY-002 | A `party_role` (`SUPPLIER`, `BILL_FROM_VENDOR`, `CUSTOMER`, `BILL_TO_CUSTOMER`) exists before the party is used on an order / PO |
| R-PARTY-003 | A `party_relationship` must not create a cycle |
| R-PARTY-004 | A `postal_address` must have `country_geo_id` and `city` |
| R-PARTY-005 | A `party_identification` type must come from `party_identification_type` |
| R-PARTY-IMM | A party in a terminal status (`PARTY_DISABLED`, `PARTY_ARCHIVED`) is read-only except via reversal / closure |
| R-PARTY-000 | Every listed approval action requires `approval_required=true` |

## Human approval

`agent.py` sets `interrupt_on` for `deactivate_party`, `archive_party` and
`onboard_vendor`. `approval_required` is true for `create_party`,
`create_party_role`, `create_contact_mech`, `create_party_relationship`,
`onboard_vendor`, `deactivate_party` and `archive_party`. Clauses 8.1 / 8.2 are
orchestrator-owned: `closure_gate` asks for the party ID and explicit
confirmation before `deactivate_party` / `archive_party` run.

## Tests

```powershell
py -3 -m pytest skills/testing/ofbiz-party -v
```

The offline suite covers `decide()`, `verify()`, the skills tree, the tool
groups/guard-rails and the memory digest. It needs no Redis, Qdrant, MCP server
or LLM. A gated live DeepEval run is available with `RUN_AGENT_EVALS=1`.
