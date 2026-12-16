# OFBiz Content Domain Agent

Sibling of `agents/orders` (O2C), `agents/purchaseorder` (P2P),
`agents/party`, `agents/product` and `agents/marketing`. Same runtime shape -
FastAPI surface, load-balanced worker pool, Redis short-term checkpointer,
Qdrant long-term store, Deep Agents subagents, and an OFBiz MCP tool layer - but
scoped to the **content** domain: content and data resources, content approvals,
web sites / pages / publish points / path aliases, surveys and survey responses.

```
ofbiz-agent-frontend ─→ agents/content (FastAPI + LangGraph/Deep Agents)
                              │
                              ├─ tools/ofbiz_tools.py ─→ ofbiz-mcp ─→ OFBiz ERP
                              └─ skills/ (content clause specification)
```

## Lifecycle covered

| Clause | Operation | Subagent |
|--------|-----------|----------|
| 5.1 | Create content / data resource, associate content | `authoring` |
| 5.2 | Content approval workflow, publish | `authoring` |
| 6.1 | Manage web site & web page | `web` |
| 6.2 | Publish point & path alias | `web` |
| 7.1 | Survey definition & questions / options | `survey` |
| 7.2 | Survey responses | `survey` |
| 8.1 | Unpublish content | orchestrator |
| 8.2 | Archive content | orchestrator |

The source (`docdev/content_domain.md`) is a **table catalogue only**: it states
no business rules, state machine or formulas. Every `R-CNT-*` rule is derived
from OFBiz entity semantics and marked `TODO-REVIEW` until a domain expert signs
it off. R-CNT-IMM and R-CNT-000 are `common` policy rows.

## Layout

```
agents/content/
├─ server.py                # FastAPI: /auth /refresh /chat /healthz
├─ agentworkflow.py         # auth/chat LangGraph + load-balanced agent pool
├─ agent.py                 # orchestrator: route → subagent packet → verify
├─ config.py                # env-driven settings
├─ systemoneconnect.py      # Jev client
├─ systemonedecition.py     # content routing policy, RouteDecision, verify()
├─ memorycompress.py        # digest compression + memory tiers
├─ contentskills.py         # ContentSkillMiddleware (skill loader)
├─ agent_builder.py         # Redis checkpointer + Qdrant store
├─ subagents/               # authoring, web, survey
├─ tools/ofbiz_tools.py     # content tool groups over the OFBiz MCP server
├─ skills/                  # content clause specification
│   ├─ SKILL.md
│   ├─ README.md
│   ├─ MANIFEST.yaml
│   ├─ assets/content-domain.md
│   ├─ _shared/             # 00-overview … 05-compliance
│   ├─ 05-authoring/
│   ├─ 06-web/
│   ├─ 07-survey/
│   └─ 08-closure/
├─ Dockerfile_content
└─ .env.example
```

## Run

```bash
# MCP server (from ofbiz-mcp/)
uvicorn src.apiserver.server:app --host 127.0.0.1 --port 8000

# Content agent
cd agents/content
py -3 server.py
```

The agent requires `REDIS_URL`, `QDRANT_URL` and `MCP_BASE_URL` at import.
MCP writes use `/mcp/content`; lookups use `/mcp/common` `performFind`.

## Guard-rails

| Rule | Meaning | Status |
|------|---------|--------|
| R-CNT-001 | `from_date < thru_date` when both set | TODO-REVIEW |
| R-CNT-002 | publish requires a `content_approval` record | TODO-REVIEW |
| R-CNT-003 | `web_site_path_alias` unique per `web_site` | TODO-REVIEW |
| R-CNT-004 | survey options come from `survey_question_option` | TODO-REVIEW |
| R-CNT-005 | `survey_response_answer` references a `survey_response` | TODO-REVIEW |
| R-CNT-IMM | terminal content is read-only except reversal | common |
| R-CNT-000 | every write sets `approval_required=true` | common |

See `skills/_shared/02-guard-rails.md` and `GENERATION_REPORT.md` for the
service substitutions (`createWebPage`, `createWebSitePublishPoint`,
`createSurveyResponseAnswer`, `unpublishContent`, `archiveContent`).
