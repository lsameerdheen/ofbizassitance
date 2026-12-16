---
name: ofbiz-content-domain
skill_id: ofbiz-content.router
description: >
  OFBiz content domain skill set: content and data resources, content approvals,
  web sites / pages / publish points / path aliases, surveys / questions /
  options and survey responses, plus orchestrator-owned content unpublish /
  archive. Includes the R-CNT guard-rails (TODO-REVIEW) derived from OFBiz
  entity semantics.
---

# Content Domain Skills

## Overview

The Content domain manages the ERP's published material and its collection
surface: content records and the data resources that carry their bytes; content
approvals that gate publication; web sites, pages, publish points and path
aliases that expose content on the web; and surveys, questions, options and
responses used to collect feedback. The source document
(`docdev/content_domain.md` / `content.md`) is a **table catalogue only**: it
states no business rules, state machine or formulas, so every guard-rail below is
derived from OFBiz entity semantics and marked `TODO-REVIEW`.

### Ports

- **Port 8098** - Content agent (default)
- **Port 8000** - OFBiz MCP server, mounts `/mcp/content` and `/mcp/common`

### Routes

| Route | Owns |
|-------|------|
| `authoring` | content, data resources, content associations, content approvals, publish |
| `web` | web sites, web pages, publish points, path aliases |
| `survey` | surveys, questions, options, responses |
| `router` | cross-cutting policy / guard-rail reference |

### Approval Required Ops

`approval_required=true` for the nine listed operations, and for every write via
R-CNT-000:

| # | Operation | Tool |
|---|-----------|------|
| 1 | create_content | `create_content` |
| 2 | create_data_resource | `create_data_resource` |
| 3 | approve_content | `approve_content` |
| 4 | create_web_site | `create_web_site` |
| 5 | create_web_page | `create_web_page` |
| 6 | create_survey | `create_survey` |
| 7 | publish_content | `publish_content` |
| 8 | unpublish_content | `unpublish_content` |
| 9 | archive_content | `archive_content` |

### Interrupt On Ops (`interrupt_on`)

| # | Tool | Reason |
|---|------|--------|
| 1 | `publish_content` | makes content publicly visible |
| 2 | `unpublish_content` | retracts published content |
| 3 | `archive_content` | terminal retirement of content |
| 4 | `create_web_site` | opens a new public web surface |

### Service Substitutions (TODO-REVIEW)

The generated MCP server does not expose five services named by (or implied
for) the domain document. The tool layer substitutes them and documents each substitution:

| Documented service | Implemented as | Reason |
|--------------------|----------------|--------|
| `createWebPage` | `createContent` + `createWebSiteContent` + `createWebSitePathAlias` (`create_web_page`) | no `createWebPage` tool is generated; `web_page` is not writable |
| `createWebSitePublishPoint` | `createWebSiteContent` with `CNT_PUBLISH_POINT_TYPE` (`add_publish_point`) | no `createWebSitePublishPoint` tool is generated |
| `createSurveyResponseAnswer` | inline `answers` on `createSurveyResponse` (`create_survey_response`) | no `createSurveyResponseAnswer` tool is generated |
| `unpublishContent` (Clause 8.1) | `setContentStatus` with `CNT_UNPUBLISHED_STATUS` (`unpublish_content`) | no unpublish service exists |
| `archiveContent` (Clause 8.2) | `setContentStatus` with `CNT_ARCHIVED_STATUS` (`archive_content`) | no archive service exists; never delete |

### Guard-rails

| Rule | Meaning | Status |
|------|---------|--------|
| R-CNT-001 | `from_date < thru_date` when both set | TODO-REVIEW |
| R-CNT-002 | publish requires a `content_approval` record | TODO-REVIEW |
| R-CNT-003 | `web_site_path_alias` unique per `web_site` | TODO-REVIEW |
| R-CNT-004 | survey options come from `survey_question_option` | TODO-REVIEW |
| R-CNT-005 | `survey_response_answer` references a `survey_response` | TODO-REVIEW |
| R-CNT-IMM | terminal content is read-only except reversal | common |
| R-CNT-000 | every write sets `approval_required=true` | common |

See `_shared/02-guard-rails.md` for the normative statements and
`assets/content-domain.md` for the source notes and substitutions.
