# OFBiz Work Effort Agent

FastAPI + LangGraph agent for the OFBiz Work Effort domain (port **8101**).
It is one of the per-domain agents in this repository and follows the same
orchestrator/subagent/middleware shape as `agents/security/` and
`agents/humanres/`.

## What it does

| Route | Subagent | Clauses |
|-------|----------|---------|
| `work` | `subagents/work_agent.py` | 5.1 create / update a work effort, 5.2 assign / schedule / link |
| `time` | `subagents/time_agent.py` | 6.1 time entry & timesheet, 6.2 timesheet approval |
| `progress` | `subagents/progress_agent.py` | 7.1 status transitions, 7.2 reporting |
| `router` | — | cross-cutting policy / guard-rail reference |
| closure | orchestrator | 8.1 close a work effort, 8.2 archive (marker, never delete) |

Writes go to `/mcp/workeffort`; lookups go through `/mcp/common`
(`performFind`).

## Runtime shape

```
ofbiz-agent-frontend :5173
        │ /auth /chat /refresh /healthz
        ▼
server.py (FastAPI :8101) → agentworkflow.py (LangGraph + 4-worker pool)
        ▼
agent.py (orchestrator: decide → dispatch → verify)
        ├── work / time / progress subagents
        └── close_work_effort / archive_work_effort (orchestrator-owned)
        ▼
tools/ofbiz_tools.py → /mcp/workeffort, /mcp/common → OFBiz
```

## Run

```powershell
cd agents/workeffort
copy .env.example .env   # then fill in REDIS_URL / QDRANT_URL / MCP_BASE_URL
py -3 server.py
```

The MCP server is started separately from `ofbiz-mcp/`:

```powershell
uvicorn src.apiserver.server:app --host 127.0.0.1 --port 8000
```

## Guard-rails and safety

- `R-WE-001` … `R-WE-005` are **TODO-REVIEW**: `docdev/workeffort_domain.md`
  attaches **no** domain rule file, so they are derived from OFBiz `workeffort`
  entity semantics. See `skills/_shared/02-guard-rails.md`.
- `R-WE-IMM` (a completed / cancelled work effort is read-only) and `R-WE-000`
  (every write needs approval) are `common` rules.
- **PII**: `work_effort` is PII-bearing. Names, descriptions, `special_terms`,
  comments, party names and contact details are never returned in the memory
  digest; the reply carries opaque IDs and structural columns (`_PII_KEYS` /
  `_redact`).
- **Time integrity**: R-WE-002 caps a time entry at 0 < hours ≤ 24 per day per
  party; R-WE-003 locks the entries of an approved timesheet.
- **Status integrity**: R-WE-004 refuses a return to a terminal status; every
  transition writes `work_effort_status` and syncs `current_status_id`.
- **Association integrity**: R-WE-005 refuses a self-link or an association that
  closes a cycle.
- **Terminal actions**: `approve_timesheet`, `close_work_effort` and
  `archive_work_effort` are in the `interrupt_on` set and require explicit human
  confirmation.
- **No deletion**: an assignment is expired, an association is closed, and an
  archive is a `work_effort_attribute` marker — no row is ever deleted.

## Service substitutions

`workeffort_domain.md` lists services loosely (and repeats `createTimeEntry`).
The WE-1 … WE-8 substitutions are documented in
`skills/assets/workeffort-domain.md`; the important ones are:

| Assumed | Used |
|---------|------|
| `updateWorkEffortStatus` | `createWorkEffortStatus` + `updateWorkEffort(currentStatusId, lastStatusUpdate)` |
| An archive / delete service | `createWorkEffortAttribute(WE_ARCHIVED=Y)` (row kept) |
| `work_effort.from_date` / `thru_date` | `estimated_*` / `actual_*` date pairs + assoc / assignment windows |
| `createTimeEntry` twice | one `create_time_entry` tool |
| assignment delete | `expireWorkEffortPartyAssignment` (row closed with `thru_date`) |

## Layout

```
agents/workeffort/
├── server.py / agentworkflow.py / agent.py / config.py
├── systemonedecition.py   # decide() + verify() + closure_plan()
├── memorycompress.py      # Redis + Qdrant + ./memory/<thread>.md
├── workeffortskills.py    # WorkEffortSkillMiddleware
├── subagents/             # _common, _factory, work, time, progress
├── tools/ofbiz_tools.py   # WORK / TIME / PROGRESS / CLOSURE groups
├── skills/                # SKILL.md, MANIFEST.yaml, _shared, 05..08 clauses
├── .env.example
└── Dockerfile_workeffort
```

## Tests

```powershell
py -3 skills/testing/ofbiz-workeffort/tests/run.py
```

The suite is offline (no Redis, Qdrant, MCP or LLM) and covers routing,
`verify()`, the skills tree/MANIFEST, the closure planner, tool-group isolation
and the PII-safe memory digest. See `skills/testing/ofbiz-workeffort/SKILL.md`.
