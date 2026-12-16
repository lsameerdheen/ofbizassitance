---
skill_id: ofbiz-content.shared.overview
parent_spec: OFBiz-CONTENT-CS-1.0
clauses: [1, 2, 3]
role: shared
status: normative
---

# Clause 1-3 - Overview, Scope and Architecture

## 1. Scope

The Content agent owns the ERP's content lifecycle and delivery surface:

- **Authoring (Clause 5):** `content`, `data_resource`, `content_assoc`,
  `content_approval`, publication.
- **Web (Clause 6):** `web_site`, `web_page`, `web_site_content`,
  `web_site_publish_point`, `web_site_path_alias`.
- **Survey (Clause 7):** `survey`, `survey_question`, `survey_question_option`,
  `survey_response`, `survey_response_answer`.
- **Closure (Clause 8):** unpublish and archive of content, owned by the
  orchestrator.

## 2. Routes and Subagents

| Route | Subagent | Clause files |
|-------|----------|--------------|
| `authoring` | `authoring` | `05-authoring/05.1`, `05.2` |
| `web` | `web` | `06-web/06.1`, `06.2` |
| `survey` | `survey` | `07-survey/07.1`, `07.2` |
| `router` | orchestrator | `SKILL.md` |
| closure | orchestrator | `08-closure/08.1`, `08.2` |

Each subagent receives only its own tool group (`AUTHORING_TOOLS`,
`WEB_TOOLS`, `SURVEY_TOOLS`) and only its own clause files. The closure tools
(`CLOSURE_TOOLS`) belong to the orchestrator.

## 3. Architecture

```
ofbiz-agent-frontend  ->  /auth /refresh /chat /healthz
agents/content/server.py            FastAPI, port 8098
agents/content/agentworkflow.py     LangGraph + LoadBalancedAgentPool
agents/content/agent.py             orchestrator (Deep Agent)
  route -> {authoring, web, survey, router}
  verify() -> R-CNT structural checks
subagents/{authoring,web,survey}_agent.py
tools/ofbiz_tools.py -> <base>/mcp/content -> OFBiz ERP
                     -> <base>/mcp/common  -> performFind
```

## 3.1 Context persistence

- **Short-term:** Redis checkpointer, thread key `user:<user_id>:content`.
- **Long-term:** Qdrant collection `ofbiz_content_memories`, digest projected to
  `./memory/<thread_id>.md`.
- Subagents are compiled with the same `checkpointer` / `store` and receive a
  compact packet `{goal, entities, skill_file, approval_required}`.

## 3.2 Per-turn flow

1. Jev (`systemonedecition.decide`) returns one `RouteDecision`.
2. `clarify` / `escalate` short-circuit without touching the agent.
3. Clause 8.1 / 8.2 short-circuit through `closure_plan()` and are executed by
   the orchestrator after explicit confirmation.
4. Otherwise exactly one subagent is tasked with the packet.
5. `verify()` checks the reply shape and the R-CNT structural invariants.

## 3.3 Ports and environment

| Component | Default |
|-----------|---------|
| Content agent | **8098** (`PORT`) |
| OFBiz MCP server | 8000, `/mcp/content` and `/mcp/common` |
| Frontend dev | 5173 |

Required at import: `REDIS_URL`, `QDRANT_URL`, `MCP_BASE_URL`. Also declared:
`AGENT_POOL_SIZE`, `CNT_*` guard-rail defaults.
