# Security Domain Skills

This directory contains all skills required for the Security domain in OFBiz.

## Files

- `SKILL.md` - skill specification, routes, approval gates, service substitutions
- `MANIFEST.yaml` - spec id (`OFBiz-SECURITY-CS-1.0`), shared files and clause groups
- `_shared/*.md` - shared overview, terms, guard-rails, formulas, table map, compliance
- `05-identity/` - identity clause (05.1 user login, 05.2 security group & permissions)
- `06-access/` - access clause (06.1 user-to-group membership, 06.2 login history audit)
- `07-closure/` - closure clause (07.1 login deactivation, 07.2 audit snapshot)
- `assets/security-domain.md` - source notes, mount map and service substitutions

## Quick start

Read `SKILL.md` first; it lists the approval gates, the `interrupt_on` set and
the service substitutions. Clause files carry YAML frontmatter (`name`,
`description`, `skill_id`, `clause`, `domain: security`, `operation_group`,
`operation_type`, `primary_tables`, `applies_rules`, `formulas`, `requires`,
`provides`, `signals`, `tags`) and the same Purpose / Preconditions / Procedure /
Postconditions / Constraints / Evidence body as the other domain agents.

## Source caveat

`docdev/security_domain.md` is a **table catalogue only**. Every `R-SEC-*` rule is
derived from OFBiz entity semantics and marked `TODO-REVIEW` in
`_shared/02-guard-rails.md`. The compliance controls and the service substitutions
were decided during generation and are recorded there, in
`assets/security-domain.md` and in `agents/security/GENERATION_REPORT.md`:

- **Credential / PII sensitivity** - a login carries credential material
  (passwords, hints, session data, LDAP identifiers) and the party behind it
  carries personal data. No tool logs or echoes either; reads return opaque
  user-login / group / permission IDs and non-credential columns, enforced in the
  tool layer (`_redact` / `_CREDENTIAL_KEYS` / `assert_no_credentials`), never
  trusted to the LLM.
- **Terminal-action confirmation** - login deactivation is terminal for the login
  and requires explicit human confirmation (`interrupt_on`); so do granting live
  access (`assign_user_security_group`) and reading the whole audit trail
  (`archive_audit_log`).
- **Segregation of duties** - a single turn must not both change permissions /
  group membership and read the audit trail (R-SEC-006); defining a group's
  permissions and assigning a login to it should be performed by different roles.
