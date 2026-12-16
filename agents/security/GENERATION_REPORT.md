# OFBiz Security Generation Report

## 1. Scope

Generated `agents/security/` from `docdev/security_domain.md`, mirroring the
completed `agents/humanres/`, `agents/marketing/` and `agents/content/` domains.
No file under `agents/orders/` or `agents/purchaseorder/` was modified.

Delivered:

- runtime: `config.py`, `server.py`, `agent.py`, `agentworkflow.py`,
  `systemonedecition.py`, `memorycompress.py`, `securityskills.py`
- subagents: `_common.py`, `_factory.py`, `identity_agent.py`,
  `access_agent.py`
- tools: `tools/ofbiz_tools.py` with `IDENTITY_TOOLS` (8), `ACCESS_TOOLS` (5),
  `CLOSURE_TOOLS` (2)
- skills: `SKILL.md`, `MANIFEST.yaml`, `README.md`, `_shared/00..05`,
  `05-identity/`, `06-access/`, `07-closure/`, `assets/security-domain.md`
- packaging: `.env.example`, `Dockerfile_security`, this README
- frontend: `security` domain entry + 4 quick prompts
- tests: `skills/testing/ofbiz-security/`

## 2. Phase A approvals

Phase A produced a reconciliation note; the user approved it and **all
substitutions S-1 … S-8** before Phase B. Key substitutions:

| # | Document assumption | Delivered behaviour |
|---|---------------------|---------------------|
| S-1 | `/mcp/security` mount | writes on `/mcp/party`, reads on `/mcp/common` |
| S-2 | `createUserLoginHistory` / `createUserLoginSession` | not called; the audit trail is read-only (OFBiz writes it) |
| S-3 | `updateUserLogin` / `removeUserLogin` | `updateUserLoginSecurity(enabled, disabledDateTime, disabledBy)`; never delete |
| S-4 | `createSecurityGroupPermission` | `addSecurityPermissionToSecurityGroup` |
| S-5 | `removeSecurityGroupPermission` | `expireSecurityPermissionToSecurityGroup` |
| S-6 | `createUserLoginSecurityGroup` | `addUserLoginToSecurityGroup` |
| S-7 | permission catalogue on `/mcp/security` | `SECURITY_PERMISSION_DOMAIN` (default `shipment`) |
| S-8 | `archive_audit_log` delete service | read-only windowed snapshot manifest |

`R-SEC-006` (segregation of duties: a turn must not both change permissions /
membership and read the audit trail) is a **derived** rule added during Phase A
and marked `TODO-REVIEW` like R-SEC-001 … R-SEC-005.

## 3. Routing and approval policy

- Routes: `identity`, `access`, `router`.
- `_SKILL_FOR`: identity → `05.1-user-login-create.md`, access →
  `06.1-user-security-group.md`, router → `SKILL.md`.
- `_CLOSURE_SKILL`: `deactivate_login` → `07.1-login-deactivate.md`,
  `archive_audit_log` → `07.2-audit-archive.md`.
- `_APPROVAL_ACTIONS` (6): `create_user_login`, `create_security_group`,
  `create_security_group_permission`, `assign_user_security_group`,
  `deactivate_login`, `archive_audit_log`, plus every write via R-SEC-000.
- `interrupt_on` (3): `deactivate_login`, `assign_user_security_group`,
  `archive_audit_log`.
- `_CLOSURE_ACTIONS`: `deactivate_login`, `archive_audit_log`; handled
  deterministically by the orchestrator via `closure_plan()` (needs login /
  needs window / needs confirmation / execute).

## 4. Compliance controls

- **Credential / PII sensitivity** — `_redact()` + `_PII_KEYS` +
  `_CREDENTIAL_KEYS` strip credential material (passwords, hints, session data,
  LDAP / external-auth identifiers) and personal data from every returned row;
  `assert_no_credentials()` rejects any leaking payload; the memory digest scrubs
  `password: …` fragments and carries only opaque user-login / group / permission
  / audit IDs.
- **Terminal-action confirmation** — `deactivate_login`,
  `assign_user_security_group` and `archive_audit_log` are `interrupt_on`
  actions; deactivation sets `enabled='N'` and never deletes the row (R-SEC-004).
- **Segregation of duties** — R-SEC-006 forbids a permission / membership change
  and an audit read in the same turn; `verify()` enforces it over
  `actions_this_turn`.

## 5. Validation performed

- `py -3 -m py_compile` on every runtime, subagent, tool and test `.py` file:
  see §6 of the build log (exit 0).
- No live stack was started and no test suite was executed for this pass; per
  instruction the only validation is syntax checking plus the offline suite that
  ships with the domain.

## 6. Known gaps / follow-ups

- All `R-SEC-001` … `R-SEC-006` semantics are `TODO-REVIEW` and need
  domain-expert sign-off.
- `system.py` decorates every tool with `@shipment_mcp`, so the permission
  catalogue is served from `/mcp/shipment` (S-7). Flip
  `SECURITY_PERMISSION_DOMAIN=system` once the generator stops mis-decorating
  that module.
- `ofbiz-agent-frontend/src/ofbiz_agent_chat.tsx` is a thin registry stub; the
  existing `src/__tests__/config.test.js` imports helpers the stub does not
  export (pre-existing gap for every domain). The security assertions were added
  consistently with the other domains.
- `agents/security/tools/ofbiz_tools.py` defaults `MCP_BASE_URL` to
  `http://localhost:8000`; set it explicitly for end-to-end runs (the frontend
  talks to `:8099`, the agent to `/mcp/party` on `:8000`).
