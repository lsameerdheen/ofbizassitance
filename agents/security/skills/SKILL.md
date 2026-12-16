---
name: ofbiz-security-domain
skill_id: ofbiz-security.router
description: >
  OFBiz security-administration domain skill set: user logins, security groups,
  the security-permission catalogue, user-login-to-security-group membership,
  access revocation, the append-only user_login_history audit trail, login
  deactivation and read-only audit snapshots. Includes the R-SEC guard-rails
  (TODO-REVIEW) derived from OFBiz entity semantics.
---

# Security Domain Skills

## Overview

The Security domain administers who may use the ERP and what they may do: it
creates and maintains **user logins** and **security groups**, maintains the
**security-permission catalogue**, grants catalogue permissions to groups,
assigns logins to groups (and revokes them), reads the append-only
**`user_login_history`** audit trail, deactivates a login, and produces read-only
audit snapshots. The source document (`docdev/security_domain.md`) is a **table
catalogue only**: it states no business rules, state machine or formulas, so
every guard-rail below is derived from OFBiz entity semantics and marked
`TODO-REVIEW`.

Credential material (passwords, password hints, session data, external-auth /
LDAP identifiers) is never logged, echoed or copied into the memory digest. Read
replies return opaque user-login / group / permission IDs and non-credential
columns only.

### Ports

- **Port 8099** - Security agent (default)
- **Port 8000** - OFBiz MCP server; there is **no** `/mcp/security` mount.
  Writes go to `/mcp/party`, the permission catalogue to `/mcp/shipment`
  (see S-7), reads to `/mcp/common`.

### Routes

| Route | Owns |
|-------|------|
| `identity` | user logins, security groups, the permission catalogue, group grants |
| `access` | user-to-group membership, revocation, the login audit trail |
| `router` | cross-cutting policy / guard-rail reference |

### Approval Required Ops

`approval_required=true` for the listed operations, and for every write via
R-SEC-000:

| # | Operation | Tool |
|---|-----------|------|
| 1 | create_user_login | `create_user_login` |
| 2 | create_security_group | `create_security_group` |
| 3 | create_security_group_permission | `create_security_group_permission` |
| 4 | assign_user_security_group | `assign_user_security_group` |
| 5 | deactivate_login | `deactivate_login` |
| 6 | archive_audit_log | `archive_audit_log` |

### Interrupt On Ops (`interrupt_on`)

| # | Tool | Reason |
|---|------|--------|
| 1 | `deactivate_login` | Clause 7.1 - terminal for the login (it can no longer sign in) |
| 2 | `assign_user_security_group` | grants access - the highest-risk write |
| 3 | `archive_audit_log` | reads the whole audit trail (R-SEC-006 / privacy) |

`create_user_login`, `create_security_group`, `create_security_permission` and
`create_security_group_permission` are approval-gated but not interrupt-gated:
they create a definition rather than granting or removing live access.

---

## Guard-Rails and Scope

All skills in this domain are subject to `_shared/02-guard-rails.md`. R-SEC-001 …
R-SEC-006 are **TODO-REVIEW** because the domain document states none; they are
derived only from OFBiz entity constraints. R-SEC-IMM and R-SEC-000 are `common`
rows.

| Rule | Meaning |
|------|---------|
| **R-SEC-001** | `user_login_id` is the primary key and must be unique; never create a duplicate login. |
| **R-SEC-002** | A login needs at least one active `user_login_security_group` row before it can be enabled, and an enabled login must keep at least one. |
| **R-SEC-003** | A `security_group_permission` grant must reference an existing `security_permission` row. |
| **R-SEC-004** | Deactivation sets `user_login.enabled='N'` with `disabled_date_time` / `disabled_by`; the row is never deleted. |
| **R-SEC-005** | `user_login_history` is append-only: no update, rewrite or delete, ever. |
| **R-SEC-006** | A single turn must not both change permissions / group membership and read the audit trail (segregation of duties). |
| **R-SEC-IMM** | A disabled login (`enabled='N'`) is read-only except via an approved reversal. |
| **R-SEC-000** | Every write requires `approval_required=true`; the `interrupt_on` subset also needs explicit human confirmation. |

---

## Subskills Structure

### Identity Clause: 05-identity/

- `05.1-user-login-create.md` - create / update a user login (R-SEC-001,
  R-SEC-002, R-SEC-IMM).
- `05.2-security-group.md` - create / rename a security group, maintain the
  permission catalogue and grant permissions to a group (R-SEC-003).

### Access Clause: 06-access/

- `06.1-user-security-group.md` - assign, re-date and revoke a login's security
  group (R-SEC-002, R-SEC-006).
- `06.2-login-history-audit.md` - read the append-only login audit trail
  (R-SEC-005, R-SEC-006).

### Closure Clause: 07-closure/ (orchestrator-owned)

- `07.1-login-deactivate.md` - deactivate a login with `enabled='N'` (R-SEC-004,
  R-SEC-IMM).
- `07.2-audit-archive.md` - produce a read-only audit snapshot manifest
  (R-SEC-005).

---

## Service Substitutions

`security_domain.md` assumes a `/mcp/security` domain and several services that
the generated server does not expose. Each substitution is repeated in the
relevant clause and in `assets/security-domain.md`.

| Original assumption | Workaround | Notes |
|---------------------|------------|-------|
| `/mcp/security` mount | writes on `/mcp/party`, reads on `/mcp/common` | S-1: no such mount in `server.py` |
| `createUserLoginHistory` / `createUserLoginSession` | not called - OFBiz writes the audit trail itself | S-2: Clauses 6.2 / 7.2 are read-only |
| `updateUserLogin` / `removeUserLogin` | `updateUserLoginSecurity(enabled, ...)`; the row is never deleted | S-3: R-SEC-004 |
| `createSecurityGroupPermission` | `addSecurityPermissionToSecurityGroup` | S-4 |
| `removeSecurityGroupPermission` | `expireSecurityPermissionToSecurityGroup` | S-5: closes the grant, never deletes |
| `createUserLoginSecurityGroup` | `addUserLoginToSecurityGroup` | S-6 |
| `createSecurityPermission` on `/mcp/security` | `SECURITY_PERMISSION_DOMAIN` (default `shipment`; `system.py` is decorated `@shipment_mcp`) | S-7 |
| `archive_audit_log` delete service | read-only windowed snapshot manifest; never deletes | S-8: R-SEC-005 |

---

## State Machine

The domain document defines **no** state machine. A login moves between
`user_login.enabled = 'Y'` and `'N'`; group membership is a date-ranged row
(`from_date` → `thru_date`). The derived markers are `TODO-REVIEW` in
`_shared/02-guard-rails.md`.

```
user_login:  enabled='Y' (has ≥1 active group, R-SEC-002)
                    │
                    └──► deactivate_login ──► enabled='N' + disabled_date_time  [read-only, R-SEC-IMM]
                                                          │
                                                          └──► approved reversal → enabled='Y'

membership:  active (no thru_date)  ──► remove_user_security_group ──► expired (thru_date set)

audit:       user_login_history rows are INSERTED by OFBiz only  [append-only, R-SEC-005]
```

---

## Formula Definitions

The domain document states **no formulas** (`_shared/03-formulas.md` is
`TODO-REVIEW`). The tool layer performs no scoring or forecasting computation.
The only derived values are structural: the date-window test, the catalogue
existence checks (R-SEC-003), the active-membership count (R-SEC-002), and the
audit-window aggregation (Clause 7.2).

---

## Skill Dependencies

- **Shared subskills**: `_shared/00-overview` ... `_shared/05-compliance`
- **Tools**: `tools/ofbiz_tools.py` (identity / access / closure groups)
- **Memory**: `memorycompress.py` for ID compression (user login, party,
  security group, permission, audit snapshot)

---

## Testing

The offline suite lives at `skills/testing/ofbiz-security/`; run:

```powershell
py -3 skills/testing/ofbiz-security/tests/run.py
```

Only syntax validation is performed for this generation pass beyond that suite
(`py -3 -m py_compile`); see `agents/security/GENERATION_REPORT.md` §6.
