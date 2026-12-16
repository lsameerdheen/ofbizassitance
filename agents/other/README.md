# OFBiz Other (Misc / Reference Data) Agent

FastAPI + LangGraph agent for the OFBiz "everything else" bucket (port **8100**).
It is one of the per-domain agents in this repository and follows the same
orchestrator/subagent/middleware shape as `agents/security/`, `agents/humanres/`
and `agents/workeffort/`.

## What it does

| Route | Subagent | Clauses |
|-------|----------|---------|
| `reference` | `subagents/reference_agent.py` | 5.1 reference data (UOM / enumeration / status), 5.2 custom time period / temporal expression |
| `documents` | `subagents/documents_agent.py` | 6.1 note / document / deliverable, 6.2 service & entity-sync configuration |
| `lookup` | `subagents/lookup_agent.py` | 7.1 read-only cross-domain `performFind` |
| `router` | — | cross-cutting policy / guard-rail reference |
| closure | orchestrator | 8.1 archive one explicit reference record (never delete) |

Reference / document services are spread across existing mounts: `/mcp/system`,
`/mcp/accounting`, `/mcp/content` and `/mcp/common` (`performFind`).

## Runtime shape

```
ofbiz-agent-frontend :5173
        │ /auth /chat /refresh /healthz
        ▼
server.py (FastAPI :8100) → agentworkflow.py (LangGraph + 4-worker pool)
        ▼
agent.py (orchestrator: decide → dispatch → verify)
        ├── reference / documents / lookup subagents
        └── archive_record (orchestrator-owned)
        ▼
tools/ofbiz_tools.py → /mcp/system, /mcp/accounting, /mcp/content, /mcp/common → OFBiz
```

## Run

```powershell
cd agents/other
copy .env.example .env   # then fill in REDIS_URL / QDRANT_URL / MCP_BASE_URL
py -3 server.py
```

The MCP server is started separately from `ofbiz-mcp/`:

```powershell
uvicorn src.apiserver.server:app --host 127.0.0.1 --port 8000
```

## Guard-rails and safety

- `R-OTH-001` … `R-OTH-005` are **TODO-REVIEW**: `docdev/other_domain.md`
  attaches **no** domain rule file, so they are derived from OFBiz reference /
  document entity semantics. See `skills/_shared/02-guard-rails.md`.
- `R-OTH-IMM` (an archived record is read-only) and `R-OTH-000` (every write
  needs approval) are `common` rules.
- **Reference integrity**: `uom.uom_type_id` must reference a real `uom_type`
  (R-OTH-001); `enumeration.enum_type_id` must reference a real
  `enumeration_type` (R-OTH-002).
- **Date integrity**: `custom_time_period.from_date < thru_date` and every dated
  UOM conversion window must not be inverted (R-OTH-003).
- **Temporal integrity**: a `temporal_expression` must resolve to at least one
  date (R-OTH-004).
- **Append-only notes**: `note_data` is never updated or deleted (R-OTH-005); a
  correction is a new note.
- **Strictly read-only lookup**: the `lookup` subagent has only `perform_find`;
  no `create*` / `update*` / `delete*` tool is exposed to it.
- **No cross-domain writes**: this agent writes only its own reference tables; a
  write that touches another domain's table belongs to that domain's agent.
- **Terminal actions**: `create_service_config`, `create_entity_sync_config` and
  `archive_record` are in the `interrupt_on` set and require explicit human
  confirmation.
- **No deletion**: `archive_record` closes a `custom_time_period` (`isClosed=Y`)
  or writes an `OTH_ARCHIVED::…` `NoteData` marker — no row is ever deleted.
- **PII / free text**: note text, document text and descriptions never enter the
  memory digest; replies and the digest carry opaque IDs only.

## Service substitutions

`other_domain.md` attaches only a table catalogue. The OT-1 … OT-6 substitutions
are documented in `skills/assets/other-domain.md`; the important ones are:

| Assumed | Used |
|---------|------|
| one `/mcp/common` mount for all reference services (OT-1) | `/mcp/system`, `/mcp/accounting`, `/mcp/content`, `/mcp/common` |
| `createNoteData` (OT-2) | `createNote` then read `NoteData` back |
| `createServiceConfig` (OT-3) | `createJobSandbox` |
| `create*` accepts the primary key (OT-4) | write, then read back the generated key |
| an archive / delete service (OT-5) | close a period or write an append-only marker; never delete |
| per-table find services (OT-6) | `performFind` via `_find_rows` |

## Tests

Offline suite: `py -3 skills/testing/ofbiz-other/tests/run.py`. It never imports
`config.py`, `agent.py` or `server.py` (those start Redis / Qdrant / the worker
pool at import). See `skills/testing/ofbiz-other/SKILL.md`.
