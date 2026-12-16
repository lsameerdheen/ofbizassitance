---
name: ofbiz-accounting-agents-testing
description: >
  Pytest + DeepEval test suite for the OFBiz accounting agent under
  agents/accounting. Covers the deterministic routing policy (decide), the
  R-ACCT reply verifier, the structural integrity of the accounting skills
  tree, and offline DeepEval scenarios derived from
  ofbiz-knowledge/domains/accounting.md. A gated live DeepEval runner is
  available with RUN_AGENT_EVALS=1.
---

# OFBiz Accounting Agent — Testing Skill

## Run

From the repository root:

```powershell
py -3 -m pytest skills/testing/ofbiz-accounting -v
```

or the shim:

```powershell
py -3 skills/testing/ofbiz-accounting/tests/run.py
```

The offline suite needs no Redis, Qdrant, MCP server or LLM: tests import only
the deterministic modules (`systemonedecition`) and the skills tree.

## Coverage

| File | What it checks |
|------|----------------|
| `test_routing.py` | `decide()` domain routing (`_SKILL_FOR`), clarify/escalate branches, approval gate for apply/settle/void/post, period close/archive skill + period-ID + confirmation (`closure_plan`) |
| `test_verify.py` | `verify()` guard-rails R-ACCT-001 … R-ACCT-007 and Clause 10.1/10.2 (`period_close` / `period_archive`) |
| `test_skills.py` | `SKILL.md` frontmatter, `MANIFEST.yaml` files exist, clause `skill_id`s, `_SKILL_FOR` paths, approval tools, shared guard-rail rules |
| `test_tools.py` | Formula helpers F-1 … F-10, period-window filter, tool-group disjointness, invoice/payment state machines (MCP client stubbed; no network) |
| `test_memory.py` | `memorycompress`: accounting ID regexes, digest Markdown round-trip, pruning |
| `test_scenarios.py` | Offline DeepEval scenarios (routing + guard-rails) from `ofbiz-knowledge/domains/accounting.md`, using deterministic `BaseMetric` subclasses over `LLMTestCase` |
| `test_live_scenarios.py` | Gated live DeepEval run (`RUN_AGENT_EVALS=1`): ToolCorrectness ≥ 0.9, TaskCompletion ≥ 0.85 |

## Non-obvious constraints

- `agents/accounting/tools/ofbiz_tools.py` opens MCP connections when its tools
  run. Do not import `agent.py`, `server.py` or `tools/` here, except in
  `test_tools.py`, which installs a stub `fastmcp` module before importing the
  tools and only touches pure helpers/tool groups (never the client).
- `test_tools.py` also imports `langchain_core.tools` for the `@tool` decorator;
  that dependency is already required by the agent runtime.
- `agents/accounting/config.py` requires `REDIS_URL` and `QDRANT_URL` at import,
  so `config` is never imported by the suite.
- `decide()` prints the Jev response; the fixtures silence it with
  `redirect_stdout`.
- `test_scenarios.py` uses real DeepEval metrics but no judge model: the two
  metrics compare strings deterministically, so scores are reproducible.
- `test_live_scenarios.py` skips at collection time unless `RUN_AGENT_EVALS=1`.

## Adding a scenario

Add a `(request, jev_overrides, expected_route)` tuple to
`ROUTING_SCENARIOS`, or a `(request, reply, rule)` tuple to
`GUARD_RAIL_SCENARIOS`, in `tests/test_scenarios.py`. Keep the scenarios tied
to a rule or state machine in `ofbiz-knowledge/domains/accounting.md`.
