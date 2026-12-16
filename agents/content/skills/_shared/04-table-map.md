---
skill_id: ofbiz-content.shared.table-map
parent_spec: OFBiz-CONTENT-CS-1.0
clauses: [4]
role: shared
status: normative
---

# Clause 4 - Table Map

## 4.T.1 Primary tables

| Table | Key | Role | Clause |
|-------|-----|------|--------|
| `content` | `content_id` | authored material | 5, 8 |
| `content_assoc` | `content_id` + `content_id_to` + `content_assoc_type_id` + `from_date` | directed link | 5 |
| `content_approval` | `content_approval_id` | approval decision | 5 |
| `data_resource` | `data_resource_id` | bytes behind content | 5 |
| `web_site` | `web_site_id` | delivery surface | 6 |
| `web_site_content` | `web_site_id` + `content_id` + `web_site_content_type_id` + `from_date` | content link / publish point | 6 |
| `web_site_path_alias` | `web_site_id` + `path_alias` + `from_date` | unique URL alias | 6 |
| `web_page` | `web_page_id` | page row (not writable) | 6 |
| `web_site_publish_point` | `content_id` | publish-point row (not writable) | 6 |
| `survey` | `survey_id` | questionnaire | 7 |
| `survey_question` | `survey_question_id` | question | 7 |
| `survey_question_option` | `survey_question_id` + `survey_option_seq_id` + `from_date` | selectable option | 7 |
| `survey_response` | `survey_response_id` | submission | 7 |
| `survey_response_answer` | `survey_response_id` + `survey_question_id` | answer | 7 |

## 4.T.2 Relationships used by guard-rails

- `content.content_type_id -> content_type.content_type_id`
- `content.data_resource_id -> data_resource.data_resource_id`
- `content.status_id -> status_item.status_id`
- `content_approval.content_id -> content.content_id`
- `content_assoc.content_id / content_id_to -> content.content_id`
- `web_site_content.content_id -> content.content_id`,
  `web_site_content.web_site_id -> web_site.web_site_id`
- `web_site_path_alias.content_id -> content.content_id`,
  `web_site_path_alias.web_site_id -> web_site.web_site_id`
- `survey_question_option.survey_question_id -> survey_question.survey_question_id`
- `survey_response_answer.survey_response_id -> survey_response.survey_response_id`

## 4.T.3 Lookup mount

All reads use `performFind` on `/mcp/common`; every write uses
`/mcp/content`. The tool layer never writes through `common`.
