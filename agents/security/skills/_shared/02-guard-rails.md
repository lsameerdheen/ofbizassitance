---
name: ofbiz-security-shared-guard-rails
skill_id: ofbiz-security.shared.guard-rails
parent_spec: OFBiz-SECURITY-CS-1.0
clauses: [4.1, 4.2, 4.3, 4.4, 4.5, 4.6]
role: shared
status: normative
description: Normative guard-rails of the OFBiz Security agent - R-SEC-001 … R-SEC-006, R-SEC-IMM, R-SEC-000 and credential handling.
---

# Clause 4 — General Requirements (Guard-Rails)

> **TODO-REVIEW** — `security_domain.md` is a table catalogue and states no
> business rules. Every R-SEC-001 … R-SEC-006 rule in this file is **derived from
> OFBiz entity semantics** and MUST be signed off by a domain expert before it is
> treated as normative. The rule identifiers are stable; the semantics are
> provisional. R-SEC-IMM and R-SEC-000 are `common` rows: they restate the
> read-only and approval policy every domain agent uses.

## 4.1 — Service invocation

**4.1.1** Every state-changing skill SHALL be executed within a database
transaction (**[TX]**).

**4.1.2** Operations SHOULD be performed through OFBiz services
(`createUserLogin`, `updateUserLoginSecurity`, `createSecurityGroup`,
`updateSecurityGroup`, `createSecurityPermission`,
`addSecurityPermissionToSecurityGroup`, `expireSecurityPermissionToSecurityGroup`,
`addUserLoginToSecurityGroup`, `updateUserLoginToSecurityGroup`,
`expireUserLoginSecurityGroup`) so that OFBiz and audit side-effects are
triggered.

**4.1.3** Direct writes SHALL be reserved for cases where no service equivalent
exists, and MUST use the documented fields (`enabled`, `disabledDateTime`,
`disabledBy`, `thruDate`).

**4.1.4** The agent SHALL NOT fabricate an identifier. Every `user_login_id`,
`party_id`, `group_id` and `permission_id` used in a state-changing call MUST come
from the user, from memory, or from a prior read in the same turn.

**4.1.5** All structural checks (date windows, entity existence, catalogue
membership, active-membership count, enable/disable flag) SHALL be computed by the
tool layer, never by the language model.

**4.1.6** There is no login delete in this agent: a login is deactivated with
Clause 7.1 (`enabled='N'`) and `user_login_history` is never touched (R-SEC-004 /
R-SEC-005).

**4.1.7** Security writes go to `/mcp/party` and the permission catalogue to
`SECURITY_PERMISSION_DOMAIN` (default `/mcp/shipment`, S-7); lookups go through
`/mcp/common` `performFind`. There is no `/mcp/security` mount (S-1).

**4.1.8 (R-SEC-CRED)** Credential material SHALL never appear in a reply, a log
line or the memory digest: `assert_no_credentials()` guards every tool return and
`_scrub_credentials()` guards the digest.

## 4.2 — Login and membership status (TODO-REVIEW)

The domain document defines **no** status machine. The derived markers are:

```
user_login:  enabled='Y' (has ≥1 active group, R-SEC-002)
                    │
                    └──► deactivate_login ──► enabled='N' + disabled_date_time  [read-only, R-SEC-IMM]
                                                          │
                                                          └──► approved reversal → enabled='Y'

membership:  active (no thru_date)  ──► remove_user_security_group ──► expired (thru_date set)

audit:       user_login_history rows are INSERTED by OFBiz only  [append-only, R-SEC-005]
```

**4.2.1** A login is **enabled** when `user_login.enabled = 'Y'` and **disabled**
when it is `'N'`. The column is a `character(1)` flag, normalised by `_flag()`.

**4.2.2** A membership / grant is **active** when `thru_date` is empty or in the
future. Revocation sets `thru_date`; nothing is deleted.

**4.2.3** A disabled login is read-only: a write to it SHALL be rejected except an
approved reversal (R-SEC-IMM).

**4.2.4** The audit trail is read-only for this agent. `user_login_history` rows
are written by OFBiz when a login is attempted; `createUserLoginHistory` /
`createUserLoginSession` do not exist (S-2).

**4.2.5** A transition not expressible in the catalogue SHALL be rejected rather
than guessed.

## 4.3 — Closure markers (TODO-REVIEW)

**4.3.1** `deactivate_login` SHALL set `enabled='N'` plus `disabled_date_time` and
`disabled_by`, using `updateUserLoginSecurity`, and SHALL NOT delete the row
(R-SEC-004).

**4.3.2** `archive_audit_log` SHALL read `user_login_history` over the requested
window and return a manifest (`audit_id`, counts, distinct logins). It SHALL NOT
insert, update or delete any row (R-SEC-005, S-8).

**4.3.3** A disabled login SHALL NOT be re-enabled by an ordinary update; the
reversal is explicit (`is_reversal=true`) after an approved reversal.

**4.3.4** An archived window is a snapshot, not a deletion: later reads of the same
window are expected to return at least the same rows.

## 4.4 — Business rules

| Clause | Rule | Source |
|--------|------|--------|
| **4.4.1 (R-SEC-001)** | `user_login_id` MUST be unique; a duplicate creation is rejected. | `TODO-REVIEW` |
| **4.4.2 (R-SEC-002)** | A login MUST have at least one active security group before it becomes `enabled='Y'`, and an enabled login MUST keep at least one. | `TODO-REVIEW` |
| **4.4.3 (R-SEC-003)** | A `security_group_permission` grant MUST reference an existing `security_permission` row. | `TODO-REVIEW` |
| **4.4.4 (R-SEC-004)** | Deactivation sets `enabled='N'`; the `user_login` row MUST NOT be deleted. | `TODO-REVIEW` |
| **4.4.5 (R-SEC-005)** | `user_login_history` is append-only: no update, rewrite or delete. | `TODO-REVIEW` |
| **4.4.6 (R-SEC-006)** | A single turn MUST NOT both change permissions / membership and read the audit trail. | `TODO-REVIEW` |
| **4.4.7 (R-SEC-IMM)** | A disabled login is read-only except an approved reversal. | `common` |
| **4.4.8 (R-SEC-000)** | All writes require `approval_required=true`; the `interrupt_on` subset (`deactivate_login`, `assign_user_security_group`, `archive_audit_log`) also requires explicit human confirmation. | `common` |

### Where each rule is enforced

| Rule | Tool enforcement | `verify()` enforcement |
|------|------------------|------------------------|
| R-SEC-001 | `create_user_login` reads `UserLogin` before creating; `user_login_unique: false` would be a lie | `intent in (user_login, user_login_security)` with `user_login_unique is False` → violation |
| R-SEC-002 | `create_user_login` starts `enabled='N'` and needs `group_ids`; `update_user_login` / `remove_user_security_group` check `_has_active_group()` | `enabled` truthy with `has_security_group is False` → violation |
| R-SEC-003 | `_require_permission()` in `create_security_group_permission` | `permission_exists is False` → violation |
| R-SEC-004 | `deactivate_login` calls `updateUserLoginSecurity(enabled='N')`, never delete | `is_disabled is False` or `row_deleted is True` → violation |
| R-SEC-005 | `audit_user_login_history` / `archive_audit_log` only read | `history_mutated` / `history_deleted` true, or `deleted_rows != 0` → violation |
| R-SEC-006 | orchestrator dispatches exactly one route per turn, so the two action sets never co-occur | `actions_this_turn` contains both a permission change and an audit read → violation |
| R-SEC-IMM | `update_user_login` refuses to enable a disabled login without `is_reversal` | `is_disabled is True` on a mutating intent without `is_reversal` / `sod_review_required` → violation |
| R-SEC-000 | every write tool returns `approval_required: true`; `decide()` sets it for every write | successful write intent with `approval_required is not True` → violation |

## 4.5 — Segregation of duties and approval (normative)

**4.5.1 (R-SEC-006)** Permission / membership change (Clauses 5.2 / 6.1) and the
audit read (Clause 6.2) SHALL NOT happen in the same turn. A user who grants access
and then reads the trail could verify their own change; split the turn.

**4.5.2** Group grants (Clause 5.2) and login-to-group assignment (Clause 6.1)
SHOULD be performed by different roles: one defines the bundle, the other hands it
out.

**4.5.3** Deactivation (Clause 7.1) and the audit snapshot (Clause 7.2) SHALL each
require explicit human confirmation (`interrupt_on`).

## 4.6 — Cross-domain and privacy controls

**4.6.1 (credential sensitivity)** A login carries credential material
(passwords, password hints, session data, LDAP / external-auth identifiers). No
tool SHALL log or echo it: replies return opaque IDs and non-credential columns
only. `_redact` drops the `_PII_KEYS` set and `_CREDENTIAL_KEYS`; the memory digest
carries IDs, not credentials. The LLM cannot override redaction.

**4.6.2 (terminal-action confirmation)** Deactivation is terminal for a login: it
requires explicit human confirmation via `interrupt_on` and is never executed from
a single ambiguous turn. The same applies to granting live access
(`assign_user_security_group`) and to reading the whole audit trail
(`archive_audit_log`).

**4.6.3** No cross-domain write. The security agent writes only security records
and never a party, product, order or accounting record.
