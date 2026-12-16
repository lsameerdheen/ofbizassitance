---
skill_id: ofbiz-content.shared.compliance
parent_spec: OFBiz-CONTENT-CS-1.0
clauses: [4]
role: shared
status: normative
---

# Clause 4 - Compliance

> **TODO-REVIEW** - the content domain document states no compliance controls.
> The controls below are the minimum the generator could justify from
> `content_approval`, `survey_response` and the publish surface. They MUST be
> reviewed by the data-protection and content owners.

## 4.C.1 Approval and segregation of duties

- **R-CNT-000** - every write sets `approval_required=true`.
- **R-CNT-002** - publication requires a `content_approval` record.
- Content authoring and content approval SHOULD use different logins (mirrors
  `content_approval`). The tool layer reports `sod_note`; it does not verify the
  login identity.

## 4.C.2 Publication controls

- `publish_content`, `unpublish_content`, `archive_content` and
  `create_web_site` require explicit human confirmation (`interrupt_on`).
- Publication is the moment content becomes externally visible; never publish
  without the approval record and the human confirmation.
- Unpublish prefers retraction over deletion: Clause 8.1 writes a status, it
  never removes history.

## 4.C.3 Survey privacy

- A `survey_response` may be linked to a `party_id` and is therefore personal
  data. Do not echo response answers outside the requesting session.
- Anonymous surveys (`is_anonymous = Y`) SHOULD NOT be joined to a party.
- R-CNT-005 ensures every answer belongs to a stored response, so answers can be
  deleted or redacted with their response.

## 4.C.4 Data integrity

- R-CNT-001 forbids inverted date windows.
- R-CNT-003 forbids alias collisions, which would silently route a URL to the
  wrong content.
- R-CNT-004 ensures an answer option exists in the catalogue before it is
  recorded.

## 4.C.5 Audit evidence

Every successful write reply carries the service used, the resolved identifier
and the applied rules. Closure replies additionally carry the resulting
`status_id` and the `is_published` / `is_unpublished` / `is_archived` markers.
