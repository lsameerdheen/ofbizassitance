---
name: ofbiz-product-agents-testing
description: >
  Pytest + DeepEval test suite for the OFBiz product agent under agents/product.
  Covers the deterministic routing policy (decide), the R-PROD reply verifier,
  the structural integrity of the product skills tree and manifest, the
  R-PROD-003 date-window and A-3 price-tolerance helpers, tool-group isolation,
  the GL-mapping rejection (A-2), the memory digest, and offline DeepEval
  scenarios derived from docdev/product_domain.md. A gated live DeepEval runner
  is available with RUN_AGENT_EVALS=1.
---

# OFBiz Product Agent — Testing Skill

## Run

From the repository root:

```powershell
py -3 -m pytest skills/testing/ofbiz-product -v
```

or the shim:

```powershell
py -3 skills/testing/ofbiz-product/tests/run.py
```

The offline suite needs no Redis, Qdrant, MCP server or LLM: tests import only
the deterministic modules (`systemonedecition`, `memorycompress`) and the
skills tree.

## Coverage

| File | What it checks |
|------|----------------|
| `test_routing.py` | `decide()` domain routing (`_SKILL_FOR`), clarify/escalate branches, the explicit seven-action approval gate, product-ID extraction and closure plans (`closure_plan`) |
| `test_verify.py` | `verify()` guard-rails R-PROD-001 … R-PROD-005, A-3, R-PROD-IMM and Clauses 8.1 / 8.2 |
| `test_skills.py` | `SKILL.md` frontmatter, `MANIFEST.yaml` groups/files, clause frontmatter keys and `skill_id`s, `_SKILL_FOR`/`_CLOSURE_SKILL` paths, the approval set, the `interrupt_on` set, shared guard-rail rules, documented service substitutions |
| `test_tools.py` | R-PROD-003 window check, A-3 tolerance ratio, truthiness/number helpers, status catalogue/terminal set, closure markers, the A-2 GL rejection, tool-group coverage/disjointness (MCP client stubbed; no network) |
| `test_memory.py` | `memorycompress`: product/price/promo/supplier ID regexes, digest Markdown round-trip, JSON round-trip, pruning |
| `test_scenarios.py` | Offline DeepEval scenarios (routing + guard-rails) from `docdev/product_domain.md`, using deterministic `BaseMetric` subclasses over `LLMTestCase` |
| `test_live_scenarios.py` | Gated live DeepEval run (`RUN_AGENT_EVALS=1`): ToolCorrectness ≥ 0.9, TaskCompletion ≥ 0.85 |

## Non-obvious constraints

- `agents/product/tools/ofbiz_tools.py` imports `fastmcp.Client` at module
  import and opens MCP connections when its tools run. `test_tools.py` installs
  a stub `fastmcp` module before importing the tools and only touches pure
  helpers/tool groups (never the client).
- `agents/product/config.py` requires `REDIS_URL`, `QDRANT_URL` and
  `MCP_BASE_URL` at import, so `config` is never imported by the suite.
- `decide()` prints the Jev response; the fixtures silence it with
  `redirect_stdout`.
- `closure_plan()` reads the product ID from the raw user text, so closure
  scenarios must include an explicit ID (`product 10001`, `PROD-2002`, …); a
  message like "archive the product" is a request for the ID.
- All R-PROD rules are `TODO-REVIEW` (the source document is a table catalogue
  with no business rules). The tests assert the current derived behaviour, not
  a signed-off domain contract.
- R-PROD-000 is tested against the document's explicit seven-tool approval
  list, not "every write"; `interrupt_on` is asserted from `agent.py` source so
  the suite does not import the orchestrator (which starts the worker pool).
- `create_product_gl_account` is exercised through the tool entrypoint to prove
  A-2: it raises `ToolException` before any MCP call.
- `test_scenarios.py` uses real DeepEval metrics but no judge model: the two
  metrics compare strings deterministically, so scores are reproducible.
- `test_live_scenarios.py` skips at collection time unless `RUN_AGENT_EVALS=1`.

## Adding a scenario

Add a `(request, jev_overrides, expected_route, expected_skill)` tuple to
`ROUTING_SCENARIOS`, or a `(request, reply, rule)` tuple to
`GUARD_RAIL_SCENARIOS`, in `tests/test_scenarios.py`. Keep the scenarios tied
to a clause or guard-rail in `agents/product/skills/`.
