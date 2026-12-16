---
name: ofbiz-shipment-agents-testing
description: >
  Pytest + DeepEval test suite for the OFBiz shipment agent under
  agents/shipment. Covers the deterministic routing policy (decide), the
  R-SHP reply verifier, the structural integrity of the shipment skills tree,
  the F-1 … F-6 formulas and shipment state machine, and offline DeepEval
  scenarios derived from ofbiz-knowledge/domains/shipment.md. A gated live
  DeepEval runner is available with RUN_AGENT_EVALS=1.
---

# OFBiz Shipment Agent — Testing Skill

## Run

From the repository root:

```powershell
py -3 -m pytest skills/testing/ofbiz-shipment -v
```

or the shim:

```powershell
py -3 skills/testing/ofbiz-shipment/tests/run.py
```

The offline suite needs no Redis, Qdrant, MCP server or LLM: tests import only
the deterministic modules (`systemonedecition`, `memorycompress`) and the
skills tree.

## Coverage

| File | What it checks |
|------|----------------|
| `test_routing.py` | `decide()` domain routing (`_SKILL_FOR`), clarify/escalate branches, approval gate for create/pick/pack/ship/deliver/close/archive, shipment-ID extraction and closure plans (`closure_plan`) |
| `test_verify.py` | `verify()` guard-rails R-SHP-001 … R-SHP-005, F-4/F-5 and Clauses 9.1/9.2 |
| `test_skills.py` | `SKILL.md` frontmatter, `MANIFEST.yaml` groups/files, clause `skill_id`s, `_SKILL_FOR`/`_CLOSURE_SKILL` paths, approval tools, shared guard-rail rules |
| `test_tools.py` | Formula helpers F-1 … F-6, tool-group coverage/disjointness, shipment state machine (MCP client stubbed; no network) |
| `test_memory.py` | `memorycompress`: shipment ID regexes, digest Markdown round-trip, pruning |
| `test_scenarios.py` | Offline DeepEval scenarios (routing + guard-rails) from `ofbiz-knowledge/domains/shipment.md`, using deterministic `BaseMetric` subclasses over `LLMTestCase` |
| `test_live_scenarios.py` | Gated live DeepEval run (`RUN_AGENT_EVALS=1`): ToolCorrectness ≥ 0.9, TaskCompletion ≥ 0.85 |

## Non-obvious constraints

- `agents/shipment/tools/ofbiz_tools.py` imports `fastmcp.Client` at module
  import and opens MCP connections when its tools run. `test_tools.py` installs
  a stub `fastmcp` module before importing the tools and only touches pure
  helpers/tool groups (never the client).
- `agents/shipment/config.py` requires `REDIS_URL`, `QDRANT_URL` and
  `MCP_BASE_URL` at import, so `config` is never imported by the suite.
- `decide()` prints the Jev response; the fixtures silence it with
  `redirect_stdout`.
- `test_scenarios.py` uses real DeepEval metrics but no judge model: the two
  metrics compare strings deterministically, so scores are reproducible.
- `test_live_scenarios.py` skips at collection time unless `RUN_AGENT_EVALS=1`.

## Adding a scenario

Add a `(request, jev_overrides, expected_route, expected_skill)` tuple to
`ROUTING_SCENARIOS`, or a `(request, reply, rule)` tuple to
`GUARD_RAIL_SCENARIOS`, in `tests/test_scenarios.py`. Keep the scenarios tied
to a rule or state machine in `ofbiz-knowledge/domains/shipment.md`.
