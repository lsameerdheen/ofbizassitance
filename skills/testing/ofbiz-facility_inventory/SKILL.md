---
name: ofbiz-facility-inventory-agents-testing
description: >
  Pytest + DeepEval test suite for the OFBiz facility & inventory agent under
  agents/facility_inventory. Covers the deterministic routing policy (decide),
  the R-FAC reply verifier, the structural integrity of the facility skills
  tree and manifest, the guard-rail arithmetic (H-1 … H-3), tool-group
  isolation, the memory digest, and offline DeepEval scenarios derived from
  docdev/fecility_inventory_domain.md. A gated live DeepEval runner is
  available with RUN_AGENT_EVALS=1.
---

# OFBiz Facility & Inventory Agent — Testing Skill

## Run

From the repository root:

```powershell
py -3 -m pytest skills/testing/ofbiz-facility_inventory -v
```

or the shim:

```powershell
py -3 skills/testing/ofbiz-facility_inventory/tests/run.py
```

The offline suite needs no Redis, Qdrant, MCP server or LLM: tests import only
the deterministic modules (`systemonedecition`, `memorycompress`) and the
skills tree.

## Coverage

| File | What it checks |
|------|----------------|
| `test_routing.py` | `decide()` domain routing (`_SKILL_FOR`), clarify/escalate branches, approval gate for create_facility/create_item/transfer/physical/variance/close/archive, facility-ID extraction and closure plans (`closure_plan`) |
| `test_verify.py` | `verify()` guard-rails R-FAC-001 … R-FAC-005 and Clauses 8.1/8.2 |
| `test_skills.py` | `SKILL.md` frontmatter, `MANIFEST.yaml` groups/files, clause frontmatter keys and `skill_id`s, `_SKILL_FOR`/`_CLOSURE_SKILL` paths, approval tools/actions, shared guard-rail rules, documented service substitutions |
| `test_tools.py` | Guard-rail arithmetic H-1 … H-3, inventory status catalogue/terminal set, closure markers, tool-group coverage/disjointness (MCP client stubbed; no network) |
| `test_memory.py` | `memorycompress`: facility/location/item/transfer/physical-inventory ID regexes, digest Markdown round-trip, pruning |
| `test_scenarios.py` | Offline DeepEval scenarios (routing + guard-rails) from `docdev/fecility_inventory_domain.md`, using deterministic `BaseMetric` subclasses over `LLMTestCase` |
| `test_live_scenarios.py` | Gated live DeepEval run (`RUN_AGENT_EVALS=1`): ToolCorrectness ≥ 0.9, TaskCompletion ≥ 0.85 |

## Non-obvious constraints

- `agents/facility_inventory/tools/ofbiz_tools.py` imports `fastmcp.Client` at
  module import and opens MCP connections when its tools run. `test_tools.py`
  installs a stub `fastmcp` module before importing the tools and only touches
  pure helpers/tool groups (never the client).
- `agents/facility_inventory/config.py` requires `REDIS_URL`, `QDRANT_URL` and
  `MCP_BASE_URL` at import, so `config` is never imported by the suite.
- `decide()` prints the Jev response; the fixtures silence it with
  `redirect_stdout`.
- `closure_plan()` reads the facility ID from the raw user text, so closure
  scenarios must include an explicit ID (`facility 10000`, `FAC-2002`, …); a
  message like "close the facility" is a request for the ID.
- All R-FAC rules are `TODO-REVIEW` (the source document is a table catalogue
  with no business rules). The tests assert the current derived behaviour, not
  a signed-off domain contract.
- `test_scenarios.py` uses real DeepEval metrics but no judge model: the two
  metrics compare strings deterministically, so scores are reproducible.
- `test_live_scenarios.py` skips at collection time unless `RUN_AGENT_EVALS=1`.

## Adding a scenario

Add a `(request, jev_overrides, expected_route, expected_skill)` tuple to
`ROUTING_SCENARIOS`, or a `(request, reply, rule)` tuple to
`GUARD_RAIL_SCENARIOS`, in `tests/test_scenarios.py`. Keep the scenarios tied
to a clause or guard-rail in `agents/facility_inventory/skills/`.
