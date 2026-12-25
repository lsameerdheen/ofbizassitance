---
name: ofbiz-content-agents-testing
description: >
  Pytest suite for the OFBiz content agent under agents/content.
  Covers deterministic routing (decide), R-CNT guard-rail verification,
  structural integrity of the content skills tree/manifest, and
  PII-safe memory digest. Offline only: no Redis, Qdrant, MCP server,
  or LLM is contacted.
---

# OFBiz Content Agent - Testing Skill

## Run

From the repository root:

```powershell
. "D:\workspace\softwares\Python3135\ofbiz\Scripts\Activate.ps1"
python -m pytest skills/testing/ofbiz-content -q
```

Or the shim:

```powershell
python skills/testing/ofbiz-content/tests/run.py
```

## Coverage

| File | What it checks |
|------|----------------|
| `test_routing.py` | `decide()` routes (authoring/web/survey/router), required-ID clarification, approval actions, interrupt-intent context, closure planning (`closure_plan`/`extract_content_id`/`is_confirmation`) |
| `test_verify.py` | `verify()` guard-rails R-CNT-000..005, R-CNT-IMM, Clause 8.1/8.2 closure evidence |
| `test_skills.py` | `SKILL.md` frontmatter, `MANIFEST.yaml` groups/files, clause frontmatter keys/skill_id prefix, `_SKILL_FOR`/`_CLOSURE_SKILL` paths, approval/interrupt sets, service substitutions |
| `test_memory.py` | `memorycompress`: content ID regexes (content/data resource/web site/survey/response), digest Markdown/JSON round-trip, pruning/budget, no PII fields |
| `test_scenarios.py` | Deterministic DeepEval scenarios (BaseMetric over LLMTestCase, no judge model) for routing + verify |

## Non-obvious constraints

- `agents/content/tools/ofbiz_tools.py` opens MCP connections at import; this suite never imports it.
- `agents/content/config.py` requires `REDIS_URL`/`QDRANT_URL`; never imported.
- `agents/content/agent.py` / `server.py` start runtime state; never imported. The `interrupt_on` set is asserted from source text.
- `decide()` calls `systemoneconnect.processRequest`; fixtures patch it and silence stdout.
- R-CNT-001..005 are `TODO-REVIEW` (domain doc is a table catalogue). Tests assert current derived behaviour, not a signed-off contract.

## Adding a scenario

Add a tuple to `ROUTING_SCENARIOS` / `GUARD_RAIL_SCENARIOS` in the relevant test file. Keep scenarios tied to a clause or guard-rail in `agents/content/skills/`.
