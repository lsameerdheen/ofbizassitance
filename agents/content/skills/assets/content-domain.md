---
skill_id: ofbiz-content.assets.domain-notes
parent_spec: OFBiz-CONTENT-CS-1.0
role: asset
status: reference
---

# Content Domain - Source Notes

`docdev/content_domain.md` and the `content.md` table catalogue define the
content domain only structurally. No business rules, status machine or formulas
are stated. This file records what the catalogue actually contains and every
substitution the generator had to make.

## Tables in scope

| Group | Tables |
|-------|--------|
| Content | `content`, `content_assoc`, `content_approval`, `content_revision`, `content_role`, `content_attribute`, `content_meta_data` |
| Data resources | `data_resource`, `data_resource_type`, `data_category`, `data_template_type` |
| Web | `web_site`, `web_page`, `web_site_content`, `web_site_path_alias`, `web_site_publish_point` |
| Survey | `survey`, `survey_question`, `survey_question_option`, `survey_question_type`, `survey_question_category`, `survey_response`, `survey_response_answer` |

## Verified MCP services (`/mcp/content`)

`createContent`, `createContentAssoc`, `createContentApproval`,
`createDataResource`, `createWebSite`, `createWebSiteContent`,
`createWebSitePathAlias`, `createSurvey`, `createSurveyQuestion`,
`createSurveyQuestionOption`, `createSurveyResponse` (inline `answers`),
`publishContent`, `setContentStatus`.

`performFind` on `/mcp/common` backs every lookup.

## Missing services and substitutions (TODO-REVIEW)

1. **`createWebPage`** is listed by the document but not generated.
   `create_web_page` writes the backing `content` row (when no `content_id` is
   supplied), a `web_site_content` link and an optional `web_site_path_alias`.
   The dedicated `web_page` row (`web_page_id`, `page_name`, `web_site_id`,
   `content_id`) is therefore not writable through the generated server.
2. **`createWebSitePublishPoint`** is not generated. `add_publish_point` writes
   a `web_site_content` row with `web_site_content_type_id =
   CNT_PUBLISH_POINT_TYPE`. The `web_site_publish_point` template / logo columns
   are not writable.
3. **`createSurveyResponseAnswer`** is not generated.
   `create_survey_response` passes an inline `answers` list to
   `createSurveyResponse`, which writes the response and its answers together.
4. **`unpublishContent`** does not exist. Clause 8.1 writes `setContentStatus`
   with `CNT_UNPUBLISHED_STATUS`.
5. **`archiveContent`** does not exist. Clause 8.2 writes `setContentStatus`
   with `CONTENT_ARCHIVED`; nothing is deleted.
6. **`content` has no `from_date` / `thru_date` columns.** R-CNT-001 is
   validated whenever a date window is supplied to `create_content`, and the
   window is stored on the association rows that do have those columns
   (`content_assoc`, `web_site_content`, `web_site_path_alias`).
7. **`publishContent` writes `CTNT_PUBLISHED`**, while the document names
   `CONTENT_PUBLISHED`. `CNT_TERMINAL_STATUSES` defaults to
   `CONTENT_ARCHIVED,CONTENT_PUBLISHED,CTNT_PUBLISHED` so both spellings are
   terminal until the catalogue is confirmed.

## Status catalogue (TODO-REVIEW)

```
CONTENT_DRAFT -> CONTENT_PENDING -> CONTENT_APPROVED -> publish -> CTNT_PUBLISHED
                                                 \-> unpublish -> CONTENT_UNPUBLISHED
CTNT_PUBLISHED / CONTENT_PUBLISHED -> archive -> CONTENT_ARCHIVED (terminal)
```

The catalogue is not stated by the document. Values are configuration keys:
`CNT_DEFAULT_CONTENT_STATUS`, `CNT_APPROVED_STATUS`, `CNT_UNPUBLISHED_STATUS`,
`CNT_ARCHIVED_STATUS`, `CNT_TERMINAL_STATUSES`.
