# Content Agent — Generation Document

## Objective

Create the content domain agent under `agents/content/`, mirroring
`agents/orders/` and `agents/purchaseorder/`. Own container, same folder
structure and runtime shape.

## Reference

- `content.md` — **table catalogue only** (content, data resources, surveys,
  web sites, CMS assets). No business-operations/rules section attached.
  Guard-rails must be derived and marked `TODO-REVIEW`.
- `agents/purchaseorder/` — reference implementation; this document is modelled
  on `purchase_order_domain.md`.

## Content operational skills

| Clause | Operation | Subagent |
|--------|-----------|----------|
| 5.1 | Create content / data resource | `authoring` |
| 5.2 | Content approval workflow | `authoring` |
| 6.1 | Manage web site & web page | `web` |
| 6.2 | Publish point & path alias | `web` |
| 7.1 | Survey definition & questions | `survey` |
| 7.2 | Survey responses | `survey` |
| 8.1 | Close / unpublish content | orchestrator |
| 8.2 | Archive content | orchestrator |

## Architecture
ofbiz-agent-frontend
│ /auth /refresh /chat /healthz
▼
agents/content/server.py FastAPI, port 8098
│
▼
agents/content/agentworkflow.py LangGraph + LoadBalancedAgentPool
│
▼
agents/content/agent.py orchestrator (Deep Agent)
│ route ∈ {authoring, web, survey, router}
│ verify() → R-CNT structural checks
▼
subagents/{authoring,web,survey}_agent.py
│
▼
tools/ofbiz_tools.py ──► ofbiz-mcp <base>/mcp/content ──► OFBiz ERP

text

### Context persistence

- **Short-term:** Redis checkpointer, thread key `user:<user_id>:content`.
- **Long-term:** Qdrant collection `ofbiz_content_memories`, digest projected to
  `./memory/<thread_id>.md`.
- Subagents compiled with the same `checkpointer`/`store`; compact packet
  `{goal, entities, skill_file, approval_required}`.

### Orchestration flow (per turn)

Same 7-step flow as P2P; `verify()` enforces the R-CNT structural checks listed
under Guard-rails.

## Skills folder structure
agents/content/skills/
├── SKILL.md
├── README.md
├── MANIFEST.yaml
├── assets/
│ └── content-domain.md ← distilled from content.md
│ (table catalogue only; guard-rails
│ TODO-REVIEW)
│
├── _shared/
│ ├── 00-overview.md
│ ├── 01-terms.md
│ ├── 02-guard-rails.md ← derived + TODO-REVIEW
│ ├── 03-formulas.md ← only if stated; else TODO-REVIEW
│ ├── 04-table-map.md
│ └── 05-compliance.md
│
├── 05-authoring/
│ ├── 05.1-content-create.md
│ └── 05.2-content-approval.md
│
├── 06-web/
│ ├── 06.1-web-site-page.md
│ └── 06.2-publish-point.md
│
├── 07-survey/
│ ├── 07.1-survey-define.md
│ └── 07.2-survey-response.md
│
└── 08-closure/
├── 08.1-content-unpublish.md
└── 08.2-content-archive.md

text

Each clause file carries YAML frontmatter (`skill_id`, `clause`, `domain:
content`, `operation_group`, `operation_type`, `primary_tables`,
`applies_rules`, `formulas`, `requires`, `provides`, `signals`, `tags`) and a
body with Purpose / Preconditions / Procedure / Postconditions / Constraints /
Evidence.

## Routing policy

| Condition | Route |
|-----------|-------|
| `wants_human` or `policy_exception` | `escalate` (super, urgent) |
| required ID missing | `clarify` with that field |
| ambiguity ≥ 0.65 | `clarify` |
| domain confidence < 0.55 | `router` |
| otherwise | the identified subagent |

`_SKILL_FOR`:

| Route | Skill file |
|-------|-----------|
| `authoring` | `skills/05-authoring/05.1-content-create.md` |
| `web` | `skills/06-web/06.1-web-site-page.md` |
| `survey` | `skills/07-survey/07.1-survey-define.md` |
| `router` | `skills/SKILL.md` |

`approval_required` is true for `create_content`, `create_data_resource`,
`approve_content`, `create_web_site`, `create_web_page`, `create_survey`,
`publish_content`, `unpublish_content`, `archive_content`.

## Guard-rails (business rules)

**TODO-REVIEW** — no business rules are stated in `content.md`. Derive only the
following structural invariants and mark each `TODO-REVIEW`:

| Rule | Meaning | Source |
|------|---------|--------|
| R-CNT-001 | `content.from_date < thru_date` when both set. | `TODO-REVIEW` |
| R-CNT-002 | Content must not be published without a `content_approval` record. | `TODO-REVIEW` |
| R-CNT-003 | `web_site_path_alias` must be unique per `web_site`. | `TODO-REVIEW` |
| R-CNT-004 | `survey_question` option must be from `survey_question_option`. | `TODO-REVIEW` |
| R-CNT-005 | `survey_response_answer` must reference a `survey_response`. | `TODO-REVIEW` |
| R-CNT-IMM | `content` in `CONTENT_ARCHIVED` / `CONTENT_PUBLISHED` terminal state is read-only except via reversal. | common |
| R-CNT-000 | All writes require `approval_required=true`. | common |

Additional controls:

- Human confirmation (`interrupt_on` in `agent.py`) for `publish_content`,
  `unpublish_content`, `archive_content`, `create_web_site`.
- Segregation of duties: content authoring and content approval SHOULD use
  different logins (mirrors the `content_approval` table).

## OFBiz services used

| Operation | Service(s) | MCP domain |
|-----------|-----------|------------|
| Authoring | `createContent`, `createContentAssoc`, `createContentApproval`, `createDataResource` | content |
| Web | `createWebSite`, `createWebPage`, `createWebSitePublishPoint`, `createWebSitePathAlias` | content |
| Survey | `createSurvey`, `createSurveyQuestion`, `createSurveyQuestionOption`, `createSurveyResponse`, `createSurveyResponseAnswer` | content |
| Lookup | `performFind` | common |

## Ports and environment

| Component | Default |
|-----------|---------|
| Content agent | **8098** (`PORT`) |
| OFBiz MCP server | 8000, mounts `/mcp/content` |
| Frontend dev | 5173 |

Required at import: `REDIS_URL`, `QDRANT_URL`, `MCP_BASE_URL`. Per-domain
`.env.example` also declares `AGENT_POOL_SIZE`.

## Deployment

```bash
docker build -f agents/content/Dockerfile_content -t ofbiz-content-agent .
docker run -p 8098:8098 --env-file agents/content/.env ofbiz-content-agent
Container runs python server.py, exposes :8098, health-checks /healthz.

Status / follow-ups
Input file is a table catalogue only. Before generating skill bodies,
author assets/content-domain.md from content.md + OFBiz service
definitions, and mark every invented rule TODO-REVIEW.

No test suite exists yet; mirror skills/testing/ofbiz-agents/ for unit
coverage of decide(), verify() and the R-CNT tool guard-rails.

Frontend still points at the O2C agent; add a domain switch to target :8098.