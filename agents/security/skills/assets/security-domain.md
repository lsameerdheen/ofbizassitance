---
name: ofbiz-security-assets-domain
description: >
  Security-domain asset note: the authoritative table catalogue, the MCP mount
  map and the S-1 … S-8 service substitutions used by the Security agent.
---

# Security Domain Asset — Table Catalogue and Substitutions

Source: `docdev/security_domain.md` (table catalogue only — no business rules)
plus `ofbiz-knowledge/domains/security.md` and the per-table docs under
`ofbiz-knowledge/tables/`.

## Tables in scope

| Table | Primary key | Purpose |
|-------|-------------|---------|
| `user_login` | `user_login_id` | login identity and security flags (`enabled`, password, hint, party) |
| `security_group` | `group_id` | a named bundle of permissions |
| `security_permission` | `permission_id` | the catalogue of permissions a group may hold |
| `security_group_permission` | (`group_id`, `permission_id`, `from_date`) | date-ranged grant of a permission to a group |
| `user_login_security_group` | (`user_login_id`, `group_id`, `from_date`) | date-ranged membership of a login in a group |
| `user_login_history` | (`user_login_id`, `from_date`) | append-only login audit trail (written by OFBiz) |
| `user_login_session` | `user_login_id`, `from_date` | session records (read-only for this agent) |
| `party` | `party_id` | the person behind a login (read-only) |

## MCP mount map

| Purpose | Mount | Services |
|---------|-------|----------|
| login / group / grant / membership writes | `/mcp/party` | `createUserLogin`, `updateUserLoginSecurity`, `createSecurityGroup`, `updateSecurityGroup`, `addSecurityPermissionToSecurityGroup`, `expireSecurityPermissionToSecurityGroup`, `addUserLoginToSecurityGroup`, `updateUserLoginToSecurityGroup`, `expireUserLoginSecurityGroup` |
| permission catalogue | `/mcp/shipment` (S-7) | `createSecurityPermission`, `updateSecurityPermission`, `securityPermissionCheck` |
| reads | `/mcp/common` | `performFind` |

## Substitutions

| # | Assumed | Actual | Reason |
|---|---------|--------|--------|
| S-1 | `/mcp/security` | `/mcp/party` writes + `/mcp/common` reads | no `/mcp/security` mount exists |
| S-2 | `createUserLoginHistory` / `createUserLoginSession` | not called; reads only | OFBiz writes the trail; the services do not exist |
| S-3 | `updateUserLogin` / `removeUserLogin` | `updateUserLoginSecurity(enabled, disabledDateTime, disabledBy)` | services do not exist; R-SEC-004 forbids deletion |
| S-4 | `createSecurityGroupPermission` | `addSecurityPermissionToSecurityGroup` | service name differs |
| S-5 | `removeSecurityGroupPermission` | `expireSecurityPermissionToSecurityGroup` | closes the grant, never deletes |
| S-6 | `createUserLoginSecurityGroup` | `addUserLoginToSecurityGroup` | service name differs |
| S-7 | `createSecurityPermission` on `/mcp/security` | `SECURITY_PERMISSION_DOMAIN` (default `shipment`) | `system.py` tools are decorated `@shipment_mcp` |
| S-8 | `archive_audit_log` delete service | read-only snapshot manifest | no archive service; R-SEC-005 is append-only |
