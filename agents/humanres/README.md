# OFBiz Human Resources Agent

FastAPI + LangGraph agent for the OFBiz Human Resources domain (port **8097**).
It is one of the per-domain agents in this repository and follows the same
orchestrator/subagent/middleware shape as `agents/marketing/` and
`agents/content/`.

## What it does

| Route | Subagent | Clauses |
|-------|----------|---------|
| `employment` | `subagents/employment_agent.py` | 5.1 employment & positions, 5.2 pay grades / salary steps / pay history |
| `performance` | `subagents/performance_agent.py` | 6.1 performance reviews, 6.2 training assignment / approval |
| `leave` | `subagents/leave_agent.py` | 7.1 leave request / approval, 7.2 termination |
| `router` | — | cross-cutting policy / guard-rail reference |
| closure | orchestrator | 8.1 payroll-period close, 8.2 HR record archive |

Writes go to `/mcp/humanres`; lookups go through `/mcp/common` (`performFind`).

## Runtime shape

```
ofbiz-agent-frontend :5173
        │ /auth /chat /refresh /healthz
        ▼
server.py (FastAPI :8097) → agentworkflow.py (LangGraph + 4-worker pool)
        ▼
agent.py (orchestrator: decide → dispatch → verify)
        ├── employment / performance / leave subagents
        └── close_payroll_period / archive_hr_record (orchestrator-owned)
        ▼
tools/ofbiz_tools.py → OFBiz MCP
```

## Run

```powershell
cd agents/humanres
copy .env.example .env   # then fill in REDIS_URL / QDRANT_URL / MCP_BASE_URL
py -3 server.py
```

The MCP server is started separately from `ofbiz-mcp/`:

```powershell
uvicorn src.apiserver.server:app --host 127.0.0.1 --port 8000
```

## Guard-rails and safety

- `R-HR-001` … `R-HR-005` are **TODO-REVIEW**: `docdev/humanres_domain.md` is a
  table catalogue and states no business rules. See
  `skills/_shared/02-guard-rails.md`.
- `R-HR-IMM` (terminated employment is read-only) and `R-HR-000` (every write
  needs approval) are `common` rules.
- **PII**: HR data is personal data. Tools redact names, contact details,
  salary, SSN and bank fields before returning a row (`_redact` /
  `_PII_KEYS`); the memory digest carries opaque IDs only.
- **Terminal actions**: `create_pay_history`, `terminate_employment` and
  `close_payroll_period` are in the `interrupt_on` set and require explicit human
  confirmation.
- **Segregation of duties**: review vs approval (and leave requester vs approver)
  should be different parties.

## Layout

```
agents/humanres/
├── server.py / agentworkflow.py / agent.py / config.py
├── systemonedecition.py   # decide() + verify() + closure_plan()
├── memorycompress.py      # Redis + Qdrant + ./memory/<thread>.md
├── humanresskills.py      # HumanresSkillMiddleware
├── subagents/             # _common, _factory, employment, performance, leave
├── tools/ofbiz_tools.py   # EMPLOYMENT / PERFORMANCE / LEAVE / CLOSURE groups
├── skills/                # SKILL.md, MANIFEST.yaml, _shared, 05..08 clauses
├── .env.example
└── Dockerfile_humanres
```

## Tests

```powershell
py -3 -m pytest skills/testing/ofbiz-humanres -v
```

The suite is offline (no Redis, Qdrant, MCP or LLM) and covers routing,
`verify()`, the skills tree/MANIFEST, the closure planner, tool-group isolation
and the PII-safe memory digest. See
`skills/testing/ofbiz-humanres/SKILL.md`.
