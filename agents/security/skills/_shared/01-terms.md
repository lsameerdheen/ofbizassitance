---
name: ofbiz-security-shared-terms
skill_id: ofbiz-security.shared.terms
parent_spec: OFBiz-SECURITY-CS-1.0
clauses: [2]
role: shared
status: normative
description: Glossary of security-domain terms used by the OFBiz Security agent.
---

# Clause 2 — Terms

| Term | Meaning |
|------|---------|
| **user login** | A `user_login` row: the credential identity that signs in (`user_login_id` is its primary key). |
| **security group** | A `security_group` row: a named bundle of permissions that can be assigned to logins. |
| **security permission** | A `security_permission` row: one catalogue entry (e.g. `OFBTOOLS_VIEW`). |
| **group grant** | A `security_group_permission` row: a date-ranged grant of one permission to one group. |
| **membership** | A `user_login_security_group` row: a date-ranged assignment of one login to one group. |
| **active** (membership / grant) | A row with no `thru_date`, or a `thru_date` in the future. |
| **enabled login** | A `user_login` whose `enabled` flag is `Y`. |
| **disabled login** | A `user_login` whose `enabled` flag is `N`; `disabled_date_time` / `disabled_by` record who and when (R-SEC-IMM). |
| **deactivation** | Clause 7.1: flip `enabled` to `N`. The row is never deleted (R-SEC-004). |
| **reversal** | Re-enabling a disabled login, only after an approved reversal (`is_reversal=true`). |
| **audit trail** | `user_login_history`: append-only records of login attempts, written by OFBiz itself (R-SEC-005). |
| **audit snapshot** | Clause 7.2: a read-only manifest of one audit window; nothing is deleted or rewritten. |
| **credential material** | Passwords, password hints, password history, session data, external-auth / LDAP identifiers. Never echoed, logged or persisted (R-SEC-CRED). |
| **segregation of duties (SoD)** | R-SEC-006: one turn must not both change permissions / membership and read the audit trail. |
| **approval_required** | Reply flag that every write must carry as `true` (R-SEC-000). |
| **interrupt_on** | The subset of tools that also needs explicit human confirmation: `deactivate_login`, `assign_user_security_group`, `archive_audit_log`. |
