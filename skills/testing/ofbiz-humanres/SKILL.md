---
name: ofbiz-humanres-agents-testing
description: >
  Pytest suite for the OFBiz human-resources agent under agents/humanres.
  Covers the deterministic routing policy (decide), the R-HR reply verifier,
  the structural integrity of the humanres skills tree and manifest, the
  R-HR-001/004/005 derived checks, the Clause 8.1/8.2 closure planner, tool
  group isolation and the PII-safe memory digest. Offline only: no Redis,
  Qdrant, MCP server or LLM is contacted.
---

# OFBiz Human Resources Agent — Testing Skill

## Run

From the repository root:

```powershell
py -3 -m pytest skills/testing/ofbiz-humanres -v
```

or the shim:

```powershell
py -3 skills/testing/ofbiz-humanres/tests/run.py
```

The offline suite needs no Redis, Qdrant, MCP server or LLM: tests import only
the deterministic modules (`systemonedecition`, `memorycompress`) and the
skills tree.

## Coverage

| File | What it checks |
|------|----------------|
| `test_routing.py` | `decide()` routes (employment / performance / leave / router), required-ID clarification, the eight-action approval set, the three-action `interrupt_on` intent, `extract_period`, `extract_party_id`, `extract_archive_type`, `is_confirmation` and `closure_plan` |
| `test_verify.py` | `verify()` guard-rails R-HR-000, R-HR-001, R-HR-002, R-HR-003, R-HR-004, R-HR-005, R-HR-IMM and Clauses 8.1 / 8.2 |
| `test_skills.py` | `SKILL.md` frontmatter, `MANIFEST.yaml` groups/files, clause frontmatter keys and `skill_id`s, `_SKILL_FOR` / `_CLOSURE_SKILL` paths, the approval set, the `interrupt_on` set, shared guard-rail rules, documented service substitutions, required `SKILL.md` frontmatter (name, description) |
| `test_memory.py` | `memorycompress`: HR ID regexes (party / employment / pay grade / review / training / leave), digest Markdown round-trip, JSON round-trip, pruning, and that the digest never carries PII keys |
| `test_tools.py` | Tool-group coverage/disjointness (EMPLOYMENT / PERFORMANCE / LEAVE / CLOSURE) with the MCP client stubbed; no network |

## Non-obvious constraints

- `agents/humanres/tools/ofbiz_tools.py` runs `asyncio.run(_startupmcp())` at
  import and opens MCP connections. `test_tools.py` stubs the MCP/fastmcp
  modules before importing the tools and only inspects the module-level tool
  groups (never the client).
- `agents/humanres/config.py` requires `REDIS_URL`, `QDRANT_URL` at import, so
  `config` is never imported by the suite.
- `agents/humanres/agent.py` starts the 4-worker pool at import; the suite reads
  its source text for the `interrupt_on` set instead of importing it.
- `decide()` calls Jev (`processRequest`); the fixtures patch it and silence the
  printed response.
- `closure_plan()` reads the period / party ID from the raw user text, so
  closure scenarios must include an explicit ID or date range.
- All R-HR-001 … R-HR-005 rules are `TODO-REVIEW` (the source document is a
  table catalogue with no business rules). The tests assert the current derived
  behaviour, not a signed-off domain contract.
- R-HR-000 is tested against the eight-tool approval list in `SKILL.md` plus the
  general "every write" rule.

## Adding a scenario

Add a `(domain, action, expected_skill)` tuple to `ROUTING_SCENARIOS`, or a
`(reply, expected_rule)` tuple to `GUARD_RAIL_SCENARIOS`, inside
`tests/test_routing.py` / `tests/test_verify.py`. Keep every scenario tied to a
clause or guard-rail in `agents/humanres/skills/`.
