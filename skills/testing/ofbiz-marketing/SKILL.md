---
name: ofbiz-marketing-agents-testing
description: >
  Pytest suite for the OFBiz marketing agent under agents/marketing.
  Covers deterministic routing (decide), R-MKTG guard-rail verification,
  structural integrity of the marketing skills tree/manifest, and
  PII-safe memory digest. Offline only: no Redis, Qdrant, MCP server,
  or LLM is contacted.
---

# OFBiz Marketing Agent - Testing Skill

## Run

From the repository root:

```powershell
. "D:\workspace\softwares\Python3135\ofbiz\Scripts\Activate.ps1"
python -m pytest skills/testing/ofbiz-marketing -q
```

Or the shim:

```powershell
python skills/testing/ofbiz-marketing/tests/run.py
```

## Coverage

| File | What it checks |
|------|----------------|
| `test_routing.py` | `decide()` routes (campaigns/segments/opportunities/router), required-ID clarification, approval actions, interrupt-intent context, closure planning (`closure_plan`/`extract_campaign_id`/`is_confirmation`) |
| `test_verify.py` | `verify()` guard-rails R-MKTG-000..005, R-MKTG-IMM, Clause 8.1/8.2 closure evidence |
| `test_skills.py` | `SKILL.md` frontmatter, `MANIFEST.yaml` groups/files, clause frontmatter keys/skill_id prefix, `_SKILL_FOR`/`_CLOSURE_SKILL` paths, approval/interrupt sets, service substitutions |
| `test_memory.py` | `memorycompress`: marketing ID regexes (campaign/contact list/segment/opportunity/tracking), digest Markdown/JSON round-trip, pruning/budget, no PII fields |
| `test_scenarios.py` | Deterministic DeepEval scenarios (BaseMetric over LLMTestCase, no judge model) for routing + verify |

## Non-obvious constraints

- `agents/marketing/tools/ofbiz_tools.py` opens MCP connections at import; this suite never imports it.
- `agents/marketing/config.py` requires `REDIS_URL`/`QDRANT_URL`; never imported.
- `agents/marketing/agent.py` / `server.py` start runtime state; never imported. The `interrupt_on` set is asserted from source text.
- `decide()` calls `systemoneconnect.processRequest`; fixtures patch it and silence stdout.
- R-MKTG-001..005 are `TODO-REVIEW` (domain doc is a table catalogue). Tests assert current derived behaviour, not a signed-off contract.

## Adding a scenario

Add a tuple to `ROUTING_SCENARIOS` / `GUARD_RAIL_SCENARIOS` in the relevant test file. Keep scenarios tied to a clause or guard-rail in `agents/marketing/skills/`.
