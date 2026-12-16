---
skill_id: ofbiz-content.shared.guard-rails
parent_spec: OFBiz-CONTENT-CS-1.0
clauses: [4.1, 4.2, 4.3, 4.4, 4.5, 4.6]
role: shared
status: normative
---

# Clause 4 - General Requirements (Guard-Rails)

> **TODO-REVIEW** - `content_domain.md` is a table catalogue and states no
> business rules. Every R-CNT-001..R-CNT-005 rule in this file is **derived from
> OFBiz entity semantics** and MUST be signed off by a domain expert before it is
> treated as normative. The rule identifiers are stable; the semantics are
> provisional. R-CNT-IMM and R-CNT-000 are `common` rows: they restate the
> read-only and approval policy every domain agent uses.

## 4.1 - Service invocation

**4.1.1** Every state-changing skill SHALL be executed within a database
transaction (**[TX]**).

**4.1.2** Operations SHOULD be performed through OFBiz services
(`createContent`, `createContentAssoc`, `createContentApproval`,
`createDataResource`, `createWebSite`, `createWebSiteContent`,
`createWebSitePathAlias`, `createSurvey`, `createSurveyQuestion`,
`createSurveyQuestionOption`, `createSurveyResponse`, `publishContent`,
`setContentStatus`) so that content and audit side-effects are triggered.

**4.1.3** Direct writes SHALL be reserved for cases where no service equivalent
exists and MUST use only the documented writable columns. Four documented
services are not generated; see 4.6 for the substitutions.

**4.1.4** The agent SHALL NOT fabricate an identifier. Every `content_id`,
`data_resource_id`, `content_approval_id`, `web_site_id`, `web_page_id`,
`publish_point_id`, `survey_id`, `survey_question_id`, `survey_response_id` and
`party_id` used in a state-changing call MUST come from the user, from memory,
or from a prior read in the same turn.

**4.1.5** All structural checks (date windows, approval existence, alias
uniqueness, option existence, response existence) SHALL be computed by the tool
layer, never by the language model.

**4.1.6** There is no content delete in this agent: content is retired with
Clause 8.1 / 8.2 (unpublish, then archive), never deleted.

**4.1.7** Every content write goes to `/mcp/content`; lookups go through
`/mcp/common` `performFind`. There is no combined content write mount.

## 4.2 - Content status (TODO-REVIEW)

The domain document defines **no** status machine. The agent accepts this
catalogue derived from the `content.status_id` FK:

```
CONTENT_DRAFT -> CONTENT_PENDING -> CONTENT_APPROVED -> publish -> CTNT_PUBLISHED
                                                 \-> unpublish -> CONTENT_UNPUBLISHED
CTNT_PUBLISHED / CONTENT_PUBLISHED -> archive -> CONTENT_ARCHIVED (terminal)
```

**4.2.1** The status SHALL be one of `CONTENT_DRAFT`, `CONTENT_PENDING`,
`CONTENT_APPROVED`, `CONTENT_PUBLISHED`, `CTNT_PUBLISHED`,
`CONTENT_UNPUBLISHED`, `CONTENT_ARCHIVED`. An unknown status SHALL be treated as
`CONTENT_DRAFT`. The set is `TODO-REVIEW`.

**4.2.2** The status is read from `content.status_id`; there is no derived
marker.

**4.2.3** A status in `CNT_TERMINAL_STATUSES` is terminal and read-only: content
SHALL NOT move out of it except through the closure path (R-CNT-IMM). The
terminal set defaults to `CONTENT_ARCHIVED,CONTENT_PUBLISHED,CTNT_PUBLISHED` and
is `TODO-REVIEW`.

**4.2.4** `publishContent` writes `CTNT_PUBLISHED`, not the document's
`CONTENT_PUBLISHED`; both spellings are terminal until the catalogue is
confirmed.

**4.2.5** A transition not expressible in the catalogue SHALL be rejected rather
than guessed.

## 4.3 - Closure markers (TODO-REVIEW)

**4.3.1** `unpublish_content` SHALL write `setContentStatus` with
`CNT_UNPUBLISHED_STATUS` (Clause 8.1). It is idempotent when content already
carries that status.

**4.3.2** `archive_content` SHALL write `setContentStatus` with
`CNT_ARCHIVED_STATUS` (`CONTENT_ARCHIVED`, Clause 8.2). It is idempotent when
content is already archived.

**4.3.3** Neither closure deletes a row. Archival is terminal: only the reversal
path may read it, and no later write may target it.

## 4.4 - Approval gate

**4.4.1** R-CNT-000: every write SHALL set `approval_required=true` in its
reply.

**4.4.2** `approval_required` is true for `create_content`,
`create_data_resource`, `approve_content`, `create_web_site`, `create_web_page`,
`create_survey`, `publish_content`, `unpublish_content`, `archive_content`, and
for every write through R-CNT-000.

**4.4.3** Human confirmation (`interrupt_on`) is required for
`publish_content`, `unpublish_content`, `archive_content` and `create_web_site`.

**4.4.4** Segregation of duties: content authoring and content approval SHOULD
use different logins (mirrors `content_approval`). The tool layer reports the
requirement; it does not verify login identity.

## 4.5 - Rule catalogue (TODO-REVIEW)

| Rule | Statement | Enforced in |
|------|-----------|-------------|
| R-CNT-001 | When both `from_date` and `thru_date` are set, `from_date` MUST be earlier than `thru_date`. | `_validate_window()` |
| R-CNT-002 | Content MUST NOT be published without a `content_approval` record. | `_require_approval_record()` |
| R-CNT-003 | `web_site_path_alias` MUST be unique per `web_site`. | `_alias_conflict()` |
| R-CNT-004 | A survey answer option MUST come from `survey_question_option`. | `_require_option()` |
| R-CNT-005 | `survey_response_answer` MUST reference an existing `survey_response`. | `_require_response()` |
| R-CNT-IMM | Content in `CONTENT_ARCHIVED` / `CONTENT_PUBLISHED` / `CTNT_PUBLISHED` is read-only except the Clause 8.1 / 8.2 reversal path. | `_require_mutable_content()`, `verify()` |
| R-CNT-000 | All writes require `approval_required=true`. | tool replies, `verify()` |

## 4.6 - Service substitutions (TODO-REVIEW)

| Documented | Implemented as | Note |
|------------|----------------|------|
| `createWebPage` | `create_web_page` = `createContent` + `createWebSiteContent` + `createWebSitePathAlias` | `web_page` row not writable |
| `createWebSitePublishPoint` | `add_publish_point` = `createWebSiteContent` with `CNT_PUBLISH_POINT_TYPE` | template / logo columns not writable |
| `createSurveyResponseAnswer` | inline `answers` on `createSurveyResponse` | response + answers written atomically |
| `unpublishContent` | `setContentStatus` (`CNT_UNPUBLISHED_STATUS`) | no unpublish service |
| `archiveContent` | `setContentStatus` (`CNT_ARCHIVED_STATUS`) | no archive service; never delete |

**4.6.1** `content` has no `from_date` / `thru_date` columns. R-CNT-001 is
validated whenever a window is supplied; the window is stored on
`content_assoc`, `web_site_content` or `web_site_path_alias`.
