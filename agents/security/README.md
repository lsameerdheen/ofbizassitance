# OFBiz Security Agent

FastAPI + LangGraph agent for the OFBiz Security domain (port **8099**).
It is one of the per-domain agents in this repository and follows the same
orchestrator/subagent/middleware shape as `agents/humanres/` and
`agents/marketing/`.

## What it does

| Route | Subagent | Clauses |
|-------|----------|---------|
| `identity` | `subagents/identity_agent.py` | 5.1 user logins, 5.2 security groups & the permission catalogue |
| `access` | `subagents/access_agent.py` | 6.1 user-to-group membership, 6.2 login-history audit |
| `router` | — | cross-cutting policy / guard-rail reference |
| closure | orchestrator | 7.1 login deactivation, 7.2 read-only audit snapshot |

There is **no `/mcp/security` mount**. Writes go to `/mcp/party`, the permission
catalogue to `SECURITY_PERMISSION_DOMAIN` (default `/mcp/shipment`), and lookups
through `/mcp/common` (`performFind`).

## Runtime shape

```
ofbiz-agent-frontend :5173
        │ /auth /chat /refresh /healthz
        ▼
server.py (FastAPI :8099) → agentworkflow.py (LangGraph + 4-worker pool)
        ▼
agent.py (orchestrator: decide → dispatch → verify)
        ├── identity / access subagents
        └── deactivate_login / archive_audit_log (orchestrator-owned)
        ▼
tools/ofbiz_tools.py → /mcp/party, /mcp/shipment, /mcp/common → OFBiz
```

## Run

```powershell
cd agents/security
copy .env.example .env   # then fill in REDIS_URL / QDRANT_URL / MCP_BASE_URL
py -3 server.py
```

The MCP server is started separately from `ofbiz-mcp/`:

```powershell
uvicorn src.apiserver.server:app --host 127.0.0.1 --port 8000
```

## Guard-rails and safety

- `R-SEC-001` … `R-SEC-006` are **TODO-REVIEW**: `docdev/security_domain.md` is a
  table catalogue and states no business rules. See
  `skills/_shared/02-guard-rails.md`.
- `R-SEC-IMM` (a disabled login is read-only) and `R-SEC-000` (every write needs
  approval) are `common` rules.
- **Credentials**: passwords, password hints, session data and LDAP /
  external-auth identifiers are never returned, logged or persisted
  (`_redact` / `_CREDENTIAL_KEYS` / `assert_no_credentials`); the memory digest
  carries opaque IDs only.
- **Append-only audit**: `user_login_history` is never updated or deleted
  (R-SEC-005). `archive_audit_log` returns a read-only snapshot manifest.
- **Terminal actions**: `deactivate_login`, `assign_user_security_group` and
  `archive_audit_log` are in the `interrupt_on` set and require explicit human
  confirmation.
- **Segregation of duties**: a single turn must not both change permissions /
  membership and read the audit trail (R-SEC-006).

## Service substitutions

`security_domain.md` assumes services that the generated MCP server does not
expose. The S-1 … S-8 substitutions are documented in
`skills/assets/security-domain.md`; the important ones are:

| Assumed | Used |
|---------|------|
| `/mcp/security` | `/mcp/party` (writes) + `/mcp/common` (reads) |
| `updateUserLogin` / `removeUserLogin` | `updateUserLoginSecurity(enabled, disabledDateTime, disabledBy)` |
| `createSecurityGroupPermission` | `addSecurityPermissionToSecurityGroup` |
| `createUserLoginSecurityGroup` | `addUserLoginToSecurityGroup` |
| `createUserLoginHistory` / `createUserLoginSession` | not called (read-only audit) |

## Layout

```
agents/security/
├── server.py / agentworkflow.py / agent.py / config.py
├── systemonedecition.py   # decide() + verify() + closure_plan()
├── memorycompress.py      # Redis + Qdrant + ./memory/<thread>.md
├── securityskills.py      # SecuritySkillMiddleware
├── subagents/             # _common, _factory, identity, access
├── tools/ofbiz_tools.py   # IDENTITY / ACCESS / CLOSURE groups
├── skills/                # SKILL.md, MANIFEST.yaml, _shared, 05..07 clauses
├── .env.example
└── Dockerfile_security
```

## Tests

```powershell
py -3 skills/testing/ofbiz-security/tests/run.py
```

The suite is offline (no Redis, Qdrant, MCP or LLM) and covers routing,
`verify()`, the skills tree/MANIFEST, the closure planner, tool-group isolation
and the credential-safe memory digest. See
`skills/testing/ofbiz-security/SKILL.md`.
