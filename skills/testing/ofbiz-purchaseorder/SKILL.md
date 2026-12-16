---
name: ofbiz-purchaseorder-agents-testing
description: >
  Standard-library unit tests for the OFBiz Procure-to-Pay (P2P) agent under
  agents/purchaseorder. Covers the deterministic routing policy, the R-P2P
  reply verifier, and the structural integrity of the P2P skills tree.
---

# OFBiz P2P Agents — Testing Skill

Runs `unittest` only (no pytest). Tests import the deterministic modules
directly (`systemonedecition`) and never import `agent.py`, `server.py` or
`tools/`, so no Redis, Qdrant, MCP server or LLM is required.

## Run

```powershell
py -3 skills/testing/ofbiz-purchaseorder/tests/run.py
```

## Coverage

| Test file | What it checks |
|-----------|----------------|
| `test_routing.py` | `decide()` domain routing, clarify/escalate branches, approval gate, `_SKILL_FOR` paths |
| `test_verify.py` | `verify()` guard-rails R-P2P-004/005/006/008/010 |
| `test_skills.py` | `SKILL.md` frontmatter, `MANIFEST.yaml` files exist, clause `skill_id`s |
