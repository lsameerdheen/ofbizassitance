# OFBiz Other (Misc / Reference Data) Generation Report

## 1. Scope

Generated `agents/other/` from `docdev/other_domain.md`, mirroring the completed
`agents/security/`, `agents/humanres/` and `agents/workeffort/` domains. No file
under `agents/orders/` or `agents/purchaseorder/` was modified.

Delivered:

- runtime: `config.py`, `server.py`, `agent.py`, `agentworkflow.py`,
  `agent_builder.py`, `systemonedecition.py`, `systemoneconnect.py`,
  `memorycompress.py`, `otherskills.py`
- subagents: `_common.py`, `_factory.py`, `reference_agent.py`,
  `documents_agent.py`, `lookup_agent.py`
- tools: `tools/ofbiz_tools.py` with `REFERENCE_TOOLS` (7), `DOCUMENTS_TOOLS` (6),
  `LOOKUP_TOOLS` (1, read-only), `CLOSURE_TOOLS` (1)
- skills: `SKILL.md`, `MANIFEST.yaml`, `README.md`, `_shared/00..05`,
  `05-reference/`, `06-documents/`, `07-lookup/`, `08-closure/`,
  `assets/other-domain.md`
- packaging: `.env.example`, `Dockerfile_other`, this report and `README.md`
- frontend: `other` domain entry + quick prompts
- tests: `skills/testing/ofbiz-other/`

## 2. Reconciliation and substitutions

`docdev/other_domain.md` attaches **only a table catalogue** (`other.md`) and no
business-operations/rules section. The OT-1 … OT-6 substitutions were confirmed
against the generated tools in
`ofbiz-mcp/src/apiserver/ofbiz_mcp/tools/{system,content,common,accounting}.py`:

| # | Document assumption | Delivered behaviour |
|---|---------------------|---------------------|
| OT-1 | all reference services on one `/mcp/common` mount | `/mcp/system`, `/mcp/accounting`, `/mcp/content`, `/mcp/common` |
| OT-2 | `createNoteData` service | `createNote` then read `NoteData` back for `noteId` (no such tool) |
| OT-3 | `createServiceConfig` service | `createJobSandbox` (no such tool) |
| OT-4 | `createEnumeration` / `createCustomTimePeriod` / `createEntitySync` accept the primary key | write, then read the generated key back |
| OT-5 | an archive / delete service | close a `custom_time_period` or write an `OTH_ARCHIVED::…` `NoteData` marker; never delete |
| OT-6 | per-table find services | `performFind` via `_find_rows` / `_find_all` / `_first` |

`R-OTH-001` … `R-OTH-005` are **derived** from OFBiz reference / document entity
semantics and marked `TODO-REVIEW`. `R-OTH-IMM` and `R-OTH-000` are `common`.

## 3. Routing and approval policy

- Routes: `reference`, `documents`, `lookup`, `router`.
- `_SKILL_FOR`: reference → `05.1-reference-lookup.md`, documents →
  `06.1-note-document.md`, lookup → `07.1-perform-find.md`, router →
  `SKILL.md`.
- `_CLOSURE_SKILL`: `archive_record` → `08.1-archive.md`; `_CLOSURE_TOOL`:
  `archive_record` → `archive_record`.
- `_MUTATING_INTENTS` (13): `uom`, `uom_conversion`, `enumeration`,
  `status_item`, `custom_time_period`, `temporal_expression`, `note_data`,
  `document`, `document_attribute`, `deliverable`, `service_config`,
  `entity_sync_config`, `archive_record`.
- `_READ_INTENTS`: `reference_lookup`, `perform_find` (plus the inherited
  `work_effort_report` key, harmless).
- Approval list: `create_note_data`, `create_document`,
  `create_custom_time_period`, `create_temporal_expression`, `create_uom`,
  `create_enumeration`, `archive_record`, plus every write via R-OTH-000.
- `interrupt_on` (3): `create_service_config`, `create_entity_sync_config`,
  `archive_record`.
- `_CLOSURE_ACTIONS`: `archive_record`; handled deterministically by the
  orchestrator via `closure_plan()` (needs target / needs confirmation /
  execute).

## 4. Compliance controls

- **PII / free text** — `_redact()` + `_PII_KEYS` drop note text, document text,
  descriptions, comments and party personal data from every returned row; the
  memory digest carries opaque UOM / enumeration / status / period / temporal
  expression / note / document / deliverable / job IDs only.
- **Append-only notes** — `create_note` is the only note tool; replies always
  report `note_updated=false`, `note_deleted=false` (R-OTH-005).
- **Strictly read-only lookup** — `LOOKUP_TOOLS = [perform_find]`; every reply
  reports `mutated=false`; `verify()` rejects a mutating lookup reply.
- **Reference integrity** — `create_uom` checks `UomType` (R-OTH-001);
  `create_enumeration` checks `EnumerationType` (R-OTH-002).
- **Date and temporal integrity** — `_validate_window` enforces R-OTH-003 on
  custom time periods and UOM conversions; `_temporal_expression_dates` enforces
  R-OTH-004.
- **Immutability** — `_ensure_mutable` refuses a write against an archived
  record (R-OTH-IMM); `archive_record` refuses an inline reversal.
- **No cross-domain writes** — `_canonical_entity` allow-lists only other-domain
  reference tables; a cross-domain table is refused.
- **No deletion** — `archive_record` closes a period or writes a marker; replies
  always report `row_deleted=false`.

## 5. Validation performed

- `py -3 -m py_compile` over every new `.py` file (see the final build report for
  the exact file list and result).
- No test suite was executed — per the build instruction, all domains are
  executed together once the set is complete.

## 6. Known follow-ups

- `R-OTH-001` … `R-OTH-005` need domain-expert sign-off (`TODO-REVIEW`).
- `systemonedecition._READ_INTENTS` still carries the copied `work_effort_report`
  key; it is inert for this domain.
- The frontend registry stub (`ofbiz-agent-chat.tsx`) does not export the helper
  functions `config.test.js` imports — a pre-existing gap shared by every domain.
