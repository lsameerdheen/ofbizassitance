---
name: ofbiz-security-shared-table-map
skill_id: ofbiz-security.shared.table-map
parent_spec: OFBiz-SECURITY-CS-1.0
clauses: [4.7]
role: shared
status: normative
description: Table map of the OFBiz Security agent - entities, keys, mounts and the tool that touches each table.
---

# Clause 4.7 — Table Map

Source: `ofbiz-knowledge/domains/security.md` and the per-table docs under
`ofbiz-knowledge/tables/`.

| Table | Primary key | Mount | Read by | Written by |
|-------|-------------|-------|---------|-----------|
| `user_login` | `user_login_id` | `/mcp/party` (write) · `/mcp/common` (read) | `get_user_login`, `_require_user_login` | `createUserLogin`, `updateUserLoginSecurity` |
| `security_group` | `group_id` | `/mcp/party` · `/mcp/common` | `get_security_group`, `_require_group` | `createSecurityGroup`, `updateSecurityGroup` |
| `security_permission` | `permission_id` | `/mcp/shipment` (S-7) · `/mcp/common` | `_require_permission` | `createSecurityPermission` |
| `security_group_permission` | (`group_id`, `permission_id`, `from_date`) | `/mcp/party` · `/mcp/common` | `get_security_group` | `addSecurityPermissionToSecurityGroup`, `expireSecurityPermissionToSecurityGroup` |
| `user_login_security_group` | (`user_login_id`, `group_id`, `from_date`) | `/mcp/party` · `/mcp/common` | `_active_groups`, `list_user_security_groups` | `addUserLoginToSecurityGroup`, `updateUserLoginToSecurityGroup`, `expireUserLoginSecurityGroup` |
| `user_login_history` | (`user_login_id`, `from_date`) | `/mcp/common` (read-only) | `audit_user_login_history`, `archive_audit_log` | — (OFBiz writes it; R-SEC-005) |
| `user_login_session` | (`user_login_id`, `from_date`) | `/mcp/common` (read-only) | — (credential material, never returned) | — |
| `party` | `party_id` | `/mcp/common` (read-only) | `_require_party` | — (owned by the party agent) |

## Important columns

- `user_login`: `enabled` (`character(1)`), `disabled_date_time`, `disabled_by`,
  `successive_failed_logins`, `require_password_change`, `current_password`,
  `password_hint`, `party_id`, `external_auth_id`, `user_ldap_dn`. There is **no**
  `status` column (R-SEC-004 uses `enabled`).
- `user_login_history`: `user_login_id`, `from_date`, `successful_login`,
  `password_used`, `visit_id`, `last_visit_id` — append-only.
- `security_group_permission` / `user_login_security_group`: `from_date` is part
  of the key; `thru_date` closes the row (never a delete).

## Credential columns (never returned)

`current_password`, `current_password_verify`, `password_hint`, `password_used`,
`session_data`, `external_auth_id`, `user_ldap_dn`. They are dropped by
`_redact()` / `_CREDENTIAL_KEYS` and rejected by `assert_no_credentials()`.
