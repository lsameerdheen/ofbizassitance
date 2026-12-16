---
name: ofbiz-security-shared-compliance
skill_id: ofbiz-security.shared.compliance
parent_spec: OFBiz-SECURITY-CS-1.0
clauses: [9]
role: shared
status: normative
description: Compliance note for the OFBiz Security agent - credential/PII sensitivity, terminal-action confirmation and segregation of duties.
---

# Clause 9 — Compliance: Credentials / PII, Terminal Actions & Segregation

`security_domain.md` requires a compliance note for this domain. Security is the
domain that holds credentials and controls access, so credential handling,
terminal-action confirmation and segregation of duties are first-class controls,
not advice.

## 9.1 — Credential and PII sensitivity is mandatory

A login row carries credential material and the party behind it carries personal
data. No tool may log or echo either:

| Data class | Examples | Handling |
|-----------|----------|----------|
| Credentials | `current_password`, `password_hint`, `password_used`, `session_data` | never returned, logged or persisted; rejected by `assert_no_credentials()` |
| Directory identity | `external_auth_id`, `user_ldap_dn` | treated as credential material |
| Identity | `user_full_name`, first / last name, birth date, SSN, passport | redacted from every reply and log (`_PII_KEYS`) |
| Contact | email, phone, address | redacted |
| Lockout state | `successive_failed_logins`, `disabled_by` | returned only as counts / operator ids, never with a secret |

`tools/ofbiz_tools.py` calls `_redact()` on every returned row (`_PII_KEYS` +
`_CREDENTIAL_KEYS`), and `memorycompress.py` scrubs `password: …` fragments and
carries only IDs, never credentials or names. The LLM cannot override redaction.

## 9.2 — Terminal-action confirmation

Deactivation (Clause 7.1) is terminal for a login, and granting live access is the
highest-risk write:

- All writes require `approval_required=true` (R-SEC-000).
- `deactivate_login`, `assign_user_security_group` and `archive_audit_log` require
  explicit human confirmation via `interrupt_on`.
- `deactivate_login` sets `enabled='N'` and never deletes the row (R-SEC-004); a
  disabled login is read-only until an approved reversal (R-SEC-IMM).
- `archive_audit_log` is read-only: it produces a snapshot manifest and deletes
  nothing (R-SEC-005, S-8).

## 9.3 — Segregation of duties

- **Permission change vs audit read (R-SEC-006)**: one turn must not both change
  permissions / group membership and read the audit trail. A user who grants access
  and then reads the trail could verify their own change.
- **Group definition vs assignment**: granting permissions to a group (Clause 5.2)
  and assigning a login to that group (Clause 6.1) SHOULD be performed by different
  roles.
- **Deactivation vs snapshot**: these are separate controlled actions and SHOULD
  be performed by different operators.

## 9.4 — Audit trail

- Every security write is approval-gated (R-SEC-000); `interrupt_on` covers
  deactivation, access assignment and the audit snapshot.
- The resolved IDs and the service substitution are returned with every reply, so
  the write is traceable.
- `user_login_history` is append-only (R-SEC-005): historical logins cannot be
  rewritten, which keeps the audit record trustworthy.

## 9.5 — Redaction

Redact credential material, party contact mechanisms and names from logs. Log the
entity ID, the service name and the applied rule, not the secret or the personal
content.
