---
skill_id: ofbiz-content.shared.terms
parent_spec: OFBiz-CONTENT-CS-1.0
clauses: [1]
role: shared
status: normative
---

# Clause 1 - Terms

| Term | Meaning | Table / field |
|------|---------|---------------|
| Content | A reusable piece of authored material addressed by `content_id`. | `content.content_id` |
| Content type | Catalogue classification of content, e.g. `DOCUMENT`. | `content.content_type_id` |
| Data resource | The byte-carrying record behind content. | `data_resource.data_resource_id` |
| Content association | Directed link between two content records. | `content_assoc` |
| Content approval | Approval decision recorded for content. | `content_approval` |
| Approval record | Any `content_approval` row for a `content_id`. | `content_approval.content_id` |
| Publish | Make approved content externally visible. | `publishContent` -> `CTNT_PUBLISHED` |
| Unpublish | Retract published content (Clause 8.1). | `setContentStatus` |
| Archive | Terminal retirement of content (Clause 8.2). | `setContentStatus` |
| Web site | A delivery surface addressed by `web_site_id`. | `web_site` |
| Web page | A page on a web site; represented here by content + link + alias rows. | `web_page` (not writable) |
| Publish point | A `web_site_content` link typed as a publish point. | `web_site_content` |
| Path alias | A unique per-site URL alias resolving to content. | `web_site_path_alias` |
| Survey | A questionnaire definition. | `survey` |
| Survey question | A question inside a survey. | `survey_question` |
| Question option | A selectable answer for a question. | `survey_question_option` |
| Survey response | One submission of a survey. | `survey_response` |
| Survey answer | One question answered inside a response. | `survey_response_answer` |
| Terminal content | Content in a read-only published / archived status (R-CNT-IMM). | `content.status_id` |
| Reversal path | The Clause 8.1 / 8.2 status transition. | `setContentStatus` |
| Guard-rail | A structural invariant enforced by the tool layer. | `R-CNT-*` |
| Approval required | The turn cannot complete without human approval. | reply `approval_required` |
