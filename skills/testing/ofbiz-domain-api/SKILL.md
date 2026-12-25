---
name: ofbiz-domain-api-testing
description: >
  Offline mocked FastAPI contract tests for all OFBiz domain agents. Covers
  base64 Basic auth validation, refresh-token handling, domain business
  operation chat calls, and deterministic DeepEval API scenarios without Redis,
  Qdrant, MCP, LLM, or OFBiz services.
---

# OFBiz domain agent API test skill

## Run

From the repository root:

```powershell
py -3 -m pytest skills/testing/ofbiz-domain-api -q
```

or:

```powershell
py -3 skills/testing/ofbiz-domain-api/tests/run.py
```

## What is covered

- `/auth` for all 13 domain agents:
  - username/password are base64 encoded as `Authorization: Basic <...>`
  - `admin`/`ofbiz` becomes `Basic YWRtaW46b2ZiaXo=`
  - the encoded token reaches the workflow as `ofbiztoken`
  - failed authentication returns 401
- `/refresh`: refresh/access tokens are forwarded to the workflow.
- `/chat`: each domain's sample business operation reaches the workflow as `ASSISTANT` with the user id and prompt.
- Missing token headers return 401.
- `test_deepeval_api.py` evaluates the same offline contracts with deterministic DeepEval metrics.

## Non-obvious constraints

- Every real `server.py` imports `agentworkflow` and most run `asyncio.run(_startup())` at import.
  `support.load_server()` injects a stub `agentworkflow` module first, so no Redis/Qdrant/MCP/LLM
  connections are made.
- The suite uses the real FastAPI app from each `agents/<domain>/server.py`, but the workflow is a fake.
- No live OFBiz credentials or services are used; the token string is only validated as a contract.
