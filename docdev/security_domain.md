# Security Agent — Generation Document

## Objective

Create the security domain agent under `agents/security/`, mirroring
`agents/orders/` and `agents/purchaseorder/`. Own container, same folder
structure and runtime shape.

## Reference

- `security.md` — **table catalogue only** (user logins, security groups and
  permissions). No business-operations/rules section attached. Guard-rails must
  be derived and marked `TODO-REVIEW`.
- `agents/purchaseorder/` — reference implementation; this document is modelled
  on `purchase_order_domain.md`.

## Security operational skills

| Clause | Operation | Subagent |
|--------|-----------|----------|
| 5.1 | Create user login | `identity` |
| 5.2 | Manage security group & permission | `identity` |
| 6.1 | Assign user to security group | `access` |
| 6.2 | Audit user login history | `access` |
| 7.1 | Close / deactivate login | orchestrator |
| 7.2 | Archive audit log | orchestrator |

## Architecture
ofbiz-agent-frontend
│ /auth /refresh /chat /healthz
▼
agents/security/server.py FastAPI, port 8099
│
▼
agents/security/agentworkflow.py LangGraph + LoadBalancedAgentPool
│
▼
agents/security/agent.py orchestrator (Deep Agent)
│ route ∈ {identity, access, router}
│ verify() → R-SEC structural checks
▼
subagents/{identity,access}_agent.py
│
▼
tools/ofbiz_tools.py ──► ofbiz-mcp <base>/mcp/security ──► OFBiz ERP

text

### Context persistence

- **Short-term:** Redis checkpointer, thread key `user:<user_id>:security`.
- **Long-term:** Qdrant collection `ofbiz_security_memories`, digest projected
  to `./memory/<thread_id>.md`.
- Subagents compiled with the same `checkpointer`/`store`; compact packet
  `{goal, entities, skill_file, approval_required}`.

### Orchestration flow (per turn)

Same 7-step flow as P2P; `verify()` enforces the R-SEC structural checks listed
under Guard-rails.

## Skills folder structure
agents/security/skills/
├── SKILL.md
├── README.md
├── MANIFEST.yaml
├── assets/
│ └── security-domain.md ← distilled from security.md
│ (table catalogue only; guard-rails
│ TODO-REVIEW)
│
├── _shared/
│ ├── 00-overview.md
│ ├── 01-terms.md
│ ├── 02-guard-rails.md ← derived + TODO-REVIEW
│ ├── 03-formulas.md ← only if stated; else TODO-REVIEW
│ ├── 04-table-map.md
│ └── 05-compliance.md ← SoD + audit-trail notes
│
├── 05-identity/
│ ├── 05.1-user-login-create.md
│ └── 05.2-security-group.md
│
├── 06-access/
│ ├── 06.1-user-security-group.md
│ └── 06.2-login-history-audit.md
│
└── 07-closure/
├── 07.1-login-deactivate.md
└── 07.2-audit-archive.md

text

Each clause file carries YAML frontmatter (`skill_id`, `clause`, `domain:
security`, `operation_group`, `operation_type`, `primary_tables`,
`applies_rules`, `formulas`, `requires`, `provides`, `signals`, `tags`) and a
body with Purpose / Preconditions / Procedure / Postconditions / Constraints /
Evidence.

## Routing policy

| Condition | Route |
|-----------|-------|
| `wants_human` or `policy_exception` | `escalate` (super, urgent) |
| required ID missing | `clarify` with that field |
| ambiguity ≥ 0.65 | `clarify` |
| domain confidence < 0.55 | `router` |
| otherwise | the identified subagent |

`_SKILL_FOR`:

| Route | Skill file |
|-------|-----------|
| `identity` | `skills/05-identity/05.1-user-login-create.md` |
| `access` | `skills/06-access/06.1-user-security-group.md` |
| `router` | `skills/SKILL.md` |

`approval_required` is true for `create_user_login`, `create_security_group`,
`create_security_group_permission`, `assign_user_security_group`,
`deactivate_login`, `archive_audit_log`.

## Guard-rails (business rules)

**TODO-REVIEW** — no business rules are stated in `security.md`. Derive only
the following structural invariants and mark each `TODO-REVIEW`:

| Rule | Meaning | Source |
|------|---------|--------|
| R-SEC-001 | `user_login` must have a unique `user_login_id`. | `TODO-REVIEW` |
| R-SEC-002 | A `user_login` must be assigned to at least one `security_group` before `enabled = 'Y'`. | `TODO-REVIEW` |
| R-SEC-003 | `security_group_permission` must reference an existing `security_permission`. | `TODO-REVIEW` |
| R-SEC-004 | Deactivating a login does not delete the row; `enabled = 'N'` only. | `TODO-REVIEW` |
| R-SEC-005 | `user_login_history` is append-only; never updated or deleted. | `TODO-REVIEW` |
| R-SEC-IMM | `user_login` rows in `enabled = 'N'` are read-only except via reversal. | common |
| R-SEC-000 | All writes require `approval_required=true`. | common |

Additional controls:

- **Segregation of duties (must be enforced in tools, not the LLM):**
  - Permission-change operations and audit-log reads MUST NOT be performed by
    the same authenticated user in the same turn.
  - `create_security_group_permission` and `assign_user_security_group` are
    high-risk; both require human confirmation.
- Human confirmation (`interrupt_on` in `agent.py`) for `deactivate_login`,
  `assign_user_security_group`, `archive_audit_log`.
- The security agent must **never** echo passwords or password hashes in any
  message; enforced in `tools/ofbiz_tools.py`.

## OFBiz services used

| Operation | Service(s) | MCP domain |
|-----------|-----------|------------|
| Identity | `createUserLogin`, `updateUserLogin`, `createSecurityGroup`, `createSecurityGroupPermission`, `createSecurityPermission` | security |
| Access | `createUserLoginSecurityGroup`, `createUserLoginHistory`, `createUserLoginSession` | security |
| Lookup | `performFind` | common |

## Ports and environment

| Component | Default |
|-----------|---------|
| Security agent | **8099** (`PORT`) |
| OFBiz MCP server | 8000, mounts `/mcp/security` |
| Frontend dev | 5173 |

Required at import: `REDIS_URL`, `QDRANT_URL`, `MCP_BASE_URL`. Per-domain
`.env.example` also declares `AGENT_POOL_SIZE`.

## Deployment

```bash
docker build -f agents/security/Dockerfile_security -t ofbiz-security-agent .
docker run -p 8099:8099 --env-file agents/security/.env ofbiz-security-agent
Container runs python server.py, exposes :8099, health-checks /healthz.

Status / follow-ups
Input file is a table catalogue only. Before generating skill bodies,
author assets/security-domain.md from security.md + OFBiz service
definitions, and mark every invented rule TODO-REVIEW.

Security-domain reviews are mandatory: this agent is the most
security-sensitive of the suite. A second reviewer sign-off is required
before shipping.

No test suite exists yet; mirror skills/testing/ofbiz-agents/ for unit
coverage of decide(), verify() and the R-SEC tool guard-rails.

Frontend still points at the O2C agent; add a domain switch to target :8099.