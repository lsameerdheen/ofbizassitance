---
skill_id: ofbiz-marketing.shared.compliance
parent_spec: OFBiz-MARKETING-CS-1.0
clauses: [9]
role: shared
status: normative
---

# Clause 9 — Compliance: Consent

`marketing_domain.md` requires a consent note for this domain. Marketing is the
one domain that touches personal outreach data, so consent is a first-class
control, not advice.

## 9.1 — Consent is mandatory for privacy-sensitive writes

Any write touching `subscription` or `contact_list_party` MUST be backed by
recorded opt-in consent:

| Write | Required evidence |
|-------|-------------------|
| `add_contact_list_party` | an accepted `contact_list_party_status` for the (party, list) pair, or a `subscription_comm_event` for a subscription of the party |
| `sign_up_contact_list` | the OFBiz `signUpForContactList` opt-in flow (verification email) |
| `create_subscription` | a valid `communication_event_id`; a `subscription_comm_event` is then written |
| `create_subscription_activity` | the subscription must already carry a `subscription_comm_event` |
| `record_subscription_comm_event` | a valid `CommunicationEvent` is required |

## 9.2 — Enforcement is in the tool layer

`tools/ofbiz_tools.py` performs the consent lookup
(`_contact_list_consent`, `_require_subscription_consent`) before calling OFBiz.
A missing consent raises `ToolException` and the write is not attempted.
`verify()` independently rejects a successful `subscription` /
`subscription_activity` / `subscription_comm_event` / `contact_list_party` reply
that does not carry `consent_recorded: true`. The LLM cannot assert consent on
its own.

## 9.3 — Data minimisation and PII

- Contact lists, contact-list parties, subscriptions and opportunities link to
  parties, so treat every ID and email in a reply as PII.
- Never echo a full email or contact mechanism beyond what the request needs.
- Never copy `contact_list_party` members or `subscription_comm_event` evidence
  into the long-term Qdrant store; the digest carries IDs, not personal data.
- The `./memory/<thread_id>.md` projection is human-readable; keep it to IDs and
  short intents.

## 9.4 — Audit trail

- Every marketing write is approval-gated (R-MKTG-000); `interrupt_on` covers
  campaign create, bulk contact-list add, close and archive.
- Consent evidence is kept as a first-class row (`subscription_comm_event`,
  `contact_list_party_status`), never as a free-text comment.
- A terminal campaign is immutable except the closure path (R-MKTG-IMM), so the
  campaign history cannot be rewritten after it is closed.

## 9.5 — Redaction

Redact party contact mechanisms, email addresses and consent comments in logs.
Log the entity ID and the consent evidence row, not the personal content.
