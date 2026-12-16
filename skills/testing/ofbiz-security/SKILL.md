---
name: ofbiz-security-agents-testing
description: >
  Pytest suite for the OFBiz security agent under agents/security.
  Covers the deterministic routing policy (decide), the R-SEC reply verifier,
  the structural integrity of the security skills tree and manifest, the
  R-SEC-001/002/003/004/005/006 derived checks, the Clause 7.1/7.2 closure
  planner, tool-group isolation, credential redaction and the credential-safe
  memory digest. Offline only: no Redis, Qdrant, MCP server or LLM is contacted.
---

# OFBiz Security Agent — Testing Skill

## Run

From the repository root:

```powershell
py -3 -m pytest skills/testing/ofbiz-security -v
```

or the shim:

```powershell
py -3 skills/testing/ofbiz-security/tests/run.py
```

The offline suite needs no Redis, Qdrant, MCP server or LLM: tests import only
the deterministic modules (`systemonedecition`, `memorycompress`) and the
skills tree.

## Coverage

| File | What it checks |
|------|----------------|
| `test_routing.py` | `decide()` routes (identity / access / router), required-ID clarification, the six-action approval set, the three-action `interrupt_on` intent, `extract_period`, `extract_user_login_id`, `extract_group_id`, `extract_permission_id`, `is_confirmation` and `closure_plan` |
| `test_verify.py` | `verify()` guard-rails R-SEC-000, R-SEC-001, R-SEC-002, R-SEC-003, R-SEC-004, R-SEC-005, R-SEC-006, R-SEC-IMM, R-SEC-CRED and Clauses 7.1 / 7.2 |
| `test_skills.py` | `SKILL.md` frontmatter, `MANIFEST.yaml` groups/files, clause frontmatter keys and `skill_id`s, `_SKILL_FOR` / `_CLOSURE_SKILL` paths, the approval set, the `interrupt_on` set, shared guard-rail rules, documented service substitutions, required `SKILL.md` frontmatter (name, description) |
| `test_memory.py` | `memorycompress`: security ID regexes (user login / party / security group / permission / audit), credential scrubbing, digest Markdown round-trip, JSON round-trip, pruning, and that the digest never carries credential/PII keys |
| `test_tools.py` | Tool-group coverage/disjointness (IDENTITY / ACCESS / CLOSURE), credential/PII redaction, `assert_no_credentials`, `_validate_window` and `_flag`, with the MCP client stubbed; no network |

## Non-obvious constraints

- `agents/security/tools/ofbiz_tools.py` opens MCP connections through
  `fastmcp.Client`. `test_tools.py` stubs the `fastmcp` module before importing
  the tools and only inspects the module-level tool groups (never the client).
- `agents/security/config.py` requires `REDIS_URL`, `QDRANT_URL` at import, so
  `config` is never imported by the suite.
- `agents/security/agent.py` starts the 4-worker pool at import; the suite reads
  its source text for the `interrupt_on` set instead of importing it.
- `decide()` calls Jev (`processRequest`); the fixtures patch it and silence the
  printed response.
- `closure_plan()` reads the login / audit window from the raw user text, so
  closure scenarios must include an explicit ID or date range / month.
- All R-SEC-001 … R-SEC-006 rules are `TODO-REVIEW` (the source document is a
  table catalogue with no business rules). The tests assert the current derived
  behaviour, not a signed-off domain contract.
- R-SEC-000 is tested against the six-tool approval list in `SKILL.md` plus the
  general "every write" rule.

## Adding a scenario

Add a `(domain, action, expected_skill)` tuple to the routing test, or a
`(reply, expected_rule)` tuple to a `TestRSec*` class, inside
`tests/test_routing.py` / `tests/test_verify.py`. Keep every scenario tied to a
clause or guard-rail in `agents/security/skills/`.
