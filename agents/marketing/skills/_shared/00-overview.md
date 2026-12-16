---
skill_id: ofbiz-marketing.shared.overview
parent_spec: OFBiz-MARKETING-CS-1.0
clauses: [1]
role: shared
status: normative
---

# Clause 1 — Overview

## 1.1 Purpose

The Marketing agent turns a user request about audiences, campaigns,
subscriptions, opportunities or tracking into exactly one marketing operation
against OFBiz, with every structural guard-rail enforced in the tool layer and in
`verify()`, and with every write approval-gated (R-MKTG-000).

## 1.2 Scope

In scope:

- **Campaigns** — `marketing_campaign`, `marketing_campaign_role`,
  `marketing_campaign_price`, `marketing_campaign_promo`,
  `marketing_campaign_note`.
- **Segments** — `contact_list`, `contact_list_party`, `contact_list_type`,
  `contact_list_party_status`, `segment_group`,
  `segment_group_classification`, `segment_group_type`.
- **Subscriptions** — `subscription`, `subscription_activity`,
  `subscription_comm_event`, `subscription_type`.
- **Opportunities** — `sales_opportunity`, `sales_opportunity_stage`,
  `sales_opportunity_history`, `sales_opportunity_role`,
  `sales_opportunity_trck_code`.
- **Tracking** — `tracking_code`, `tracking_code_order`,
  `tracking_code_visit`, `tracking_code_type`.
- **Closure** — campaign close (8.1) and archive (8.2).

Out of scope (route to `router` or escalate):

- Party master data, product prices / promos as owned by the product agent,
  order creation, invoicing and GL posting.
- Deleting a campaign. A campaign is retired with Clause 8.1 / 8.2.

## 1.3 Runtime shape

```
frontend :5173
   │ /auth /chat /refresh /healthz
   ▼
agents/marketing/server.py  (FastAPI, :8096)
   ▼
agentworkflow.py  (LangGraph auth/chat + LoadBalancedAgentPool)
   ▼
agent.py  (orchestrator; decide → dispatch → verify)
   ├── subagents/campaigns_agent.py     (Clauses 5.1 / 5.2)
   ├── subagents/segments_agent.py      (Clauses 6.1 / 6.2)
   ├── subagents/opportunities_agent.py (Clauses 7.1 / 7.2)
   └── close_campaign / archive_campaign (Clauses 8.1 / 8.2)
   ▼
tools/ofbiz_tools.py → /mcp/marketing, /mcp/order, /mcp/common → OFBiz
```

## 1.4 Persistence

- Short-term: Redis checkpointer, thread key `user:<user_id>:marketing`.
- Long-term: Qdrant collection `ofbiz_marketing_memories`; the digest is
  projected to `./memory/<thread_id>.md`.
- Memory tracks open campaign / contact-list / segment-group / opportunity /
  tracking-code IDs and pending approvals.

## 1.5 Per-turn flow

1. `decide(user_text, memory_digest)` asks Jev one System One request.
2. Clarify / escalate short-circuit without touching a subagent.
3. A closure action is handled deterministically by the orchestrator.
4. Otherwise the orchestrator dispatches exactly one subagent with
   `{goal, entities, skill_file, approval_required}`.
5. The subagent calls the narrow tool group for its clause.
6. `verify()` checks the reply's R-MKTG structure before it is returned.
7. `compress_memory()` folds the turn into the digest.
