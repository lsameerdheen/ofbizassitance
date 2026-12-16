---
skill_id: ofbiz-humanres.shared.compliance
parent_spec: OFBiz-HUMANRES-CS-1.0
clauses: [9]
role: shared
status: normative
---

# Clause 9 — Compliance: PII / HR Data, Termination, Payroll & Segregation

`humanres_domain.md` requires a compliance note for this domain. Human Resources
is the domain that holds the most sensitive personal data, so PII handling,
termination/payroll confirmation and segregation of duties are first-class
controls, not advice.

## 9.1 — PII / HR-data sensitivity is mandatory

HR data is personal data. No tool may log or echo full PII:

| Data class | Examples | Handling |
|-----------|----------|----------|
| Identity | first / last name, birth date, SSN, passport, gender, marital status | redacted from every reply and log (`_PII_KEYS`) |
| Contact | email, phone, address, bank account / routing number | redacted |
| Compensation | `pay_history.amount`, `salary_step_new.amount` | returned only when the caller asks for pay; never copied into memory digests |
| Leave / performance | leave reasons, review comments | treat as sensitive; prefer IDs and catalogued codes |

`tools/ofbiz_tools.py` calls `_redact()` on every returned row (`_PII_KEYS`), and
`memorycompress.py` carries only IDs, never names, salaries or contact details.
The LLM cannot override redaction.

## 9.2 — Termination and payroll confirmation

Termination (Clause 7.2) and payroll close (Clause 8.1) are terminal, irreversible
actions:

- Both require `approval_required=true` (R-HR-000).
- Both require explicit human confirmation via `interrupt_on`
  (`terminate_employment`, `close_payroll_period`).
- `terminate_employment` requires a catalogued `termination_type_id` **and**
  `termination_reason_id` (R-HR-005); the tool refuses a bare end date.
- A terminated employment is read-only (R-HR-IMM); a closed period / archived
  record is read-only except a new record starting after the archived date.

## 9.3 — Segregation of duties

- **Review vs approval**: a performance review (Clause 6.1) and its downstream
  approval (payroll close 8.1, termination 7.2) SHOULD use different user logins.
  When the employee and manager are the same party, `create_perf_review` surfaces
  `sod_review_required=true`.
- **Leave request vs approval**: the requester and the approver
  (`approver_party_id`) SHOULD be different parties.
- **Termination vs payroll close**: these are separate terminal actions and
  SHOULD be performed by different roles.

## 9.4 — Audit trail

- Every humanres write is approval-gated (R-HR-000); `interrupt_on` covers pay
  history, termination and payroll close.
- The service, applied rules and resolved IDs are returned with every reply
  (`service`, `service_substitution`), so the write is traceable.
- A closed period / archived record keeps its rows (`thru_date`), never deletes
  them, so history cannot be rewritten.

## 9.5 — Redaction

Redact party contact mechanisms, names and compensation details in logs. Log the
entity ID, the service name and the applied rule, not the personal content.
