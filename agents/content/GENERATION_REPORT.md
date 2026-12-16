# Content Domain Agent - Generation Report

Source document: `docdev/content_domain.md` (**table catalogue only** - no
business rules, state machine or formulas)
Reference table catalogue: `ofbiz-knowledge/domains/content.md`
Blueprint: `agents/marketing/` for the tree and closure pattern; `agents/orders/`
for the O2C runtime
Generated: 2026-12-13
Port: **8098**

---

## 1. Reconciliation note (Phase A)

| Doc requirement | Implementation | Match |
|-----------------|----------------|-------|
| Port 8098, `/auth` `/refresh` `/chat` `/healthz` | `server.py`, `config.py` (`PORT` default 8098) | yes |
| `LoadBalancedAgentPool` + LangGraph auth/chat machine | `agentworkflow.py` (`AGENT_POOL_SIZE`) | yes |
| Routes: authoring, web, survey, router | `systemonedecition.py` `_SKILL_FOR` | yes |
| 3 subagents + orchestrator-owned 8.1 / 8.2 | `agent.py` + `subagents/` + `CLOSURE_TOOLS` | yes |
| `decide()` / `verify()` separation | `systemonedecition.py` | yes |
| Skills tree with Clauses 5, 6, 7, 8 + shared 0-5 / compliance | `skills/` (see §2) | yes |
| Thread key `user:<user_id>:content` | `agentworkflow.py` | yes |
| Qdrant collection `ofbiz_content_memories` | `config.py`, `.env.example` | yes |
| `interrupt_on`: `publish_content`, `unpublish_content`, `archive_content`, `create_web_site` | `agent.py` | yes |
| `approval_required`: `create_content`, `create_data_resource`, `approve_content`, `create_web_site`, `create_web_page`, `create_survey`, `publish_content`, `unpublish_content`, `archive_content` | `systemonedecition.py` `_APPROVAL_ACTIONS` | yes |
| MCP mount for content writes, common reads | `tools/ofbiz_tools.py`, `config.py` (`/mcp/content`, `/mcp/common`) | yes |
| Guard-rails R-CNT-001..005, R-CNT-IMM, R-CNT-000 | `skills/_shared/02-guard-rails.md`, tools, `verify()` | yes (all TODO-REVIEW except IMM/000) |
| No invented state machine | content status catalogue + closure markers | TODO-REVIEW |
| Frontend switch to `:8098` | `ofbiz-agent-frontend/src/ofbiz_agent_chat.tsx` | yes (`content` entry) |
| Per-domain `.env.example` declares `AGENT_POOL_SIZE` | `.env.example` | yes |

### TODO-REVIEW list

The source document is a table catalogue only. Every `R-CNT-*` rule is derived
from OFBiz entity semantics and marked `TODO-REVIEW` in
`skills/_shared/02-guard-rails.md`:

- **R-CNT-001** - `from_date` must be earlier than `thru_date` when both are
  set. `content` has no date columns, so the window is validated and stored on
  the association rows that do.
- **R-CNT-002** - content must not be published without a `content_approval`
  record.
- **R-CNT-003** - `web_site_path_alias` must be unique per `web_site`.
- **R-CNT-004** - a survey answer option must come from
  `survey_question_option`.
- **R-CNT-005** - `survey_response_answer` must reference an existing
  `survey_response`.
- **R-CNT-IMM** - content in `CONTENT_ARCHIVED` / `CONTENT_PUBLISHED` /
  `CTNT_PUBLISHED` is read-only except the closure path (common).
- **R-CNT-000** - every write requires `approval_required=true`; the
  `interrupt_on` subset also needs explicit human confirmation (common).

No formula is stated by the document; only guard-rail predicates (window_valid,
is_terminal, alias_unique, approval_exists) are defined in
`skills/_shared/03-formulas.md`.

### Phase A decisions

| Ref | Decision |
|-----|----------|
| **C-1** | `createWebPage` is not generated. `create_web_page` writes the backing `content` row (when no `content_id` is supplied), a `web_site_content` link and an optional `web_site_path_alias`. The dedicated `web_page` row is not writable. TODO-REVIEW. |
| **C-2** | `createWebSitePublishPoint` is not generated. `add_publish_point` writes a `web_site_content` row with `web_site_content_type_id = CNT_PUBLISH_POINT_TYPE`; publish-point template / logo columns are not writable. TODO-REVIEW. |
| **C-3** | `createSurveyResponseAnswer` is not generated. `create_survey_response` passes an inline `answers` list to `createSurveyResponse`, which writes the response and its answers atomically. TODO-REVIEW. |
| **C-4** | There is no `unpublishContent` service. Clause 8.1 writes `setContentStatus` with `CNT_UNPUBLISHED_STATUS`. TODO-REVIEW. |
| **C-5** | There is no `archiveContent` service. Clause 8.2 writes `setContentStatus` with `CONTENT_ARCHIVED`; nothing is deleted. TODO-REVIEW. |
| **C-6** | `publishContent` writes `CTNT_PUBLISHED`, not the document's `CONTENT_PUBLISHED`. `CNT_TERMINAL_STATUSES` defaults to `CONTENT_ARCHIVED,CONTENT_PUBLISHED,CTNT_PUBLISHED`; `verify()` and the tool layer compare upper-cased statuses. TODO-REVIEW. |
| **C-7** | `content` has no `from_date` / `thru_date` columns. R-CNT-001 is enforced whenever a window is supplied; the window is stored on `content_assoc`, `web_site_content` or `web_site_path_alias`. TODO-REVIEW. |
| **C-8** | The document states no formulas, so the agent invents none. Every returned value comes from the services. |
| **C-9** | Segregation of duties (authoring vs approval login) is reported as `sod_note`; it is not verified because the tool layer has no login identity. TODO-REVIEW. |

---

## 2. Files generated

```
agents/content/
├─ .env.example                        PORT=8098, CNT_* guard-rail keys
├─ Dockerfile_content                  python server.py, EXPOSE 8098, /healthz check
├─ README.md
├─ GENERATION_REPORT.md                # this file
├─ config.py
├─ systemoneconnect.py                 # copied from agents/marketing (domain-neutral)
├─ systemonedecition.py                # content routing policy, RouteDecision, verify()
├─ agent.py                            # orchestrator + closure gate/tools
├─ agentworkflow.py                    # auth/chat LangGraph + pool
├─ agent_builder.py                    # Redis checkpointer + Qdrant store
├─ memorycompress.py                   # memory tiers, content entity buckets
├─ contentskills.py                    # ContentSkillMiddleware
├─ subagents/
│  ├─ __init__.py
│  ├─ _factory.py                      # build_content_subagent
│  ├─ _common.py                       # shared prompts + JSON contract
│  ├─ authoring_agent.py
│  ├─ web_agent.py
│  └─ survey_agent.py
├─ tools/
│  ├─ __init__.py
│  └─ ofbiz_tools.py                   # AUTHORING_TOOLS, WEB_TOOLS, SURVEY_TOOLS, CLOSURE_TOOLS
└─ skills/
   ├─ SKILL.md
   ├─ README.md
   ├─ MANIFEST.yaml
   ├─ assets/content-domain.md
   ├─ _shared/00-overview.md … 05-compliance.md
   ├─ 05-authoring/05.1-content-create.md
   ├─ 05-authoring/05.2-content-approval.md
   ├─ 06-web/06.1-web-site-page.md
   ├─ 06-web/06.2-publish-point.md
   ├─ 07-survey/07.1-survey-define.md
   ├─ 07-survey/07.2-survey-response.md
   ├─ 08-closure/08.1-content-unpublish.md
   └─ 08-closure/08.2-content-archive.md
```

## 3. Tool groups

| Group | Tools | Mount |
|-------|-------|-------|
| `AUTHORING_TOOLS` | `create_content`, `create_data_resource`, `associate_content`, `approve_content`, `publish_content`, `get_content` | `/mcp/content` (+ `/mcp/common` reads) |
| `WEB_TOOLS` | `create_web_site`, `create_web_page`, `add_publish_point`, `add_path_alias`, `get_web_site` | `/mcp/content` (+ `/mcp/common` reads) |
| `SURVEY_TOOLS` | `create_survey`, `add_survey_question`, `add_survey_question_option`, `create_survey_response`, `get_survey` | `/mcp/content` (+ `/mcp/common` reads) |
| `CLOSURE_TOOLS` | `unpublish_content`, `archive_content` | `/mcp/content` (orchestrator-owned) |

Guard-rail helpers in the tool layer: `_validate_window` (R-CNT-001),
`_require_approval_record` (R-CNT-002), `_alias_conflict` (R-CNT-003),
`_require_option` (R-CNT-004), `_require_response` (R-CNT-005),
`_require_mutable_content` (R-CNT-IMM), and `approval_required=True` on every
write reply (R-CNT-000).

## 4. Closure pattern

`systemonedecition.closure_plan(action, user_text)` extracts one explicit
`content_id` and returns `needs_content_id` / `needs_confirmation` /
`execute`. `agent.py` gates on that plan, asks for confirmation, then calls
`unpublish_content` or `archive_content` directly (never a subagent) and runs
`verify()` on the reply.

## 5. Open items

1. **Live validation** - only `py -3 -m py_compile` was run. `agentworkflow.py`
   and `agent_builder.py` need `REDIS_URL` / `QDRANT_URL` and a running Redis +
   Qdrant; `server.py` starts the worker pool at import.
2. **MCP bridge URL** - `agentworkflow.py` defaults `MCP_SERVER_URL` to
   `http://localhost:8000/mcp` (the legacy auth/health bridge), while the tool
   layer uses `MCP_BASE_URL` + `/mcp/content`. Set both explicitly for
   end-to-end runs.
3. **Status catalogue** - `CNT_*` status values (draft / pending / approved /
   unpublished / archived, and `CTNT_PUBLISHED`) are TODO-REVIEW.
4. **`web_page` / `web_site_publish_point` persistence** - the generated server
   cannot write these rows. If a consumer needs the dedicated rows, a custom
   MCP tool must be added.
5. **No test suite** - there is no `skills/testing/ofbiz-content/` yet; mirror
   `skills/testing/ofbiz-agents/` to cover `decide()`, `verify()`,
   `closure_plan()` and the R-CNT tool guard-rails with stubs.
6. **Frontend** - the `content` entry and quick prompts were added to the domain
   registry; the repo's registry stub / `config.test.js` mismatch predates this
   domain (see AGENTS.md).
