---
name: test-ofbiz-agents
description: >
  Offline unit suite for the agents/orders orchestrator. Use when changing
  agent.py, systemonedecition.py, memorycompress.py, or orderskills.py, or when
  verifying routing, guard-rails, memory digests and the async turn flow.
  Standard library unittest only (no pytest, no Redis/Qdrant/LLM/OFBiz).
---

# OFBiz agents test skill

## Run

From the repository root:

```powershell
py -3 skills/testing/ofbiz-agents/tests/run.py
```

Run one module or one test with plain unittest:

```powershell
py -3 -m unittest discover -s skills/testing/ofbiz-agents/tests -p "test_routing.py" -v
```

`tests/run.py` discovers from the tests directory, so prefer it over module
paths when unsure.

## What is covered

| File | Subject |
| --- | --- |
| `test_routing.py` | `systemonedecition.decide` policy branches and `verify` guard-rails |
| `test_guard_rails.py` | `agent.orchestrate`: clarify/escalate short-circuits, compact packet, thread config, reply extraction |
| `test_orchestrator.py` | `agent.orchestrate_async`: token forwarding, user context, compression scoping |
| `test_memory.py` | `memorycompress`: ID regex, digest JSON round-trip, pruning, LLM-failure fallback |

## Non-obvious constraints

- `tools/ofbiz_tools.py` opens an MCP connection at import. `tests/support.py`
  installs a stub `tools.ofbiz_tools` in `sys.modules` first; import `agent`
  only through `support.load_agent_module()`, never directly at module import.
- `config.py` requires `REDIS_URL` and `QDRANT_URL` at import.
  `support.bootstrap_env()` sets inert defaults (db 15, local Qdrant URL).
  Tests must never make real network calls.
- `decide` prints debug output; `test_routing.py` silences it with
  `redirect_stdout`.
- `compress_memory` writes all three memory tiers and a Markdown projection.
  Tests patch `_pg_enqueue`, `_load_memory_md` and `_write_memory_md`; keep it
  that way so the suite stays hermetic.
- Do not import `agent_builder` or run `agents/orders/eval/smoke.py` here: they
  require live Redis/Qdrant/LLM.

## Live DeepEval runs

`agents/orders/eval/orders_test.py` is a plain-Python (no pytest) DeepEval
runner and is not part of this skill. It is opt-in: it exits early unless
`RUN_AGENT_EVALS=1`, needs the live Redis/Qdrant/LLM/OFBiz stack, and keeps the
thresholds ToolCorrectness >= 0.9 and TaskCompletion >= 0.85.

## Adding a test

Put `test_*.py` in `tests/`, import `support` first, then the module under test.
Use `unittest.IsolatedAsyncioTestCase` for coroutines. Add no new dependencies.
