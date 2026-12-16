---
name: ofbiz-workeffort-agents-testing
description: >
  Pytest suite for the OFBiz work-effort agent under agents/workeffort.
  Covers the deterministic routing policy (decide), the R-WE reply verifier,
  the structural integrity of the work-effort skills tree and manifest, the
  R-WE-001/002/003/004/005 derived checks, the Clause 8.1/8.2 closure planner,
  tool-group isolation, PII redaction and the PII-safe memory digest. Offline
  only: no Redis, Qdrant, MCP server or LLM is contacted.
---

# OFBiz Work Effort Agent — Testing Skill

## Run

From the repository root:

```powershell
py -3 -m pytest skills/testing/ofbiz-workeffort -v
```

or the shim:

```powershell
py -3 skills/testing/ofbiz-workeffort/tests/run.py
```

The offline suite needs no Redis, Qdrant, MCP server or LLM: tests import only
the deterministic modules (`systemonedecition`, `memorycompress`) and the
skills tree.

## Coverage

| File | What it checks |
|------|----------------|
| `test_routing.py` | `decide()` routes (work / time / progress / router), required-ID clarification, the seven-action approval set, the three-action `interrupt_on` intent, `extract_period`, `extract_work_effort_id`, `extract_party_id`, `extract_timesheet_id`, `extract_status_id`, `is_confirmation` and `closure_plan` |
| `test_verify.py` | `verify()` guard-rails R-WE-000, R-WE-001, R-WE-002, R-WE-003, R-WE-004, R-WE-005, R-WE-IMM and Clauses 8.1 / 8.2 |
| `test_skills.py` | `SKILL.md` frontmatter, `MANIFEST.yaml` groups/files, clause frontmatter keys and `skill_id`s, `_SKILL_FOR` / `_CLOSURE_SKILL` paths, the approval set, the `interrupt_on` set, shared guard-rail rules, documented service substitutions, required `SKILL.md` frontmatter (name, description) |
| `test_memory.py` | `memorycompress`: work-effort ID regexes (work effort / party / timesheet / time entry / status), credential scrubbing, digest Markdown round-trip, JSON round-trip, pruning, and that the digest never carries PII keys |
| `test_tools.py` | Tool-group coverage/disjointness (WORK / TIME / PROGRESS / CLOSURE), work-effort PII redaction, `_validate_window`, `_active`, `_check_hours`, `_is_terminal`, `_is_approved_timesheet` and `_archive_id`, with the MCP client stubbed; no network |

## Non-obvious constraints

- `agents/workeffort/tools/ofbiz_tools.py` opens MCP connections through
  `fastmcp.Client`. `test_tools.py` stubs the `fastmcp` module before importing
  the tools and only inspects the module-level tool groups and pure helpers
  (never the client).
- `agents/workeffort/config.py` requires `REDIS_URL`, `QDRANT_URL`,
  `MCP_BASE_URL` at import, so `config` is never imported by the suite.
- `agents/workeffort/agent.py` starts the 4-worker pool at import; the suite
  reads its source text for the `interrupt_on` set instead of importing it.
- `decide()` calls Jev (`processRequest`); the fixtures patch it and silence the
  printed response.
- `closure_plan()` reads the work-effort ID from the raw user text, so closure
  scenarios must include an explicit ID.
- All R-WE-001 … R-WE-005 rules are `TODO-REVIEW` (the source document attaches
  no rule file and states no business rules). The tests assert the current
  derived behaviour, not a signed-off domain contract.
- R-WE-000 is tested against the seven-tool approval list in `SKILL.md` plus the
  general "every write" rule.

## Adding a scenario

Add a `(domain, action, expected_skill)` tuple to the routing test, or a
`(reply, expected_rule)` tuple to a `TestRWe*` class, inside
`tests/test_routing.py` / `tests/test_verify.py`. Keep every scenario tied to a
clause or guard-rail in `agents/workeffort/skills/`.
