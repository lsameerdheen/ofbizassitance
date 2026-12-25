# OFBiz Assistance

Order-to-Cash assistant for Apache OFBiz.

## Components

- agents/orders/ — FastAPI + LangGraph/Deep Agents backend (server.py, default port 8089)
- ofbiz-mcp/ — FastMCP server exposing OFBiz tools over MCP (/mcp/<domain>, default port 8000)
- ofbiz-agent-frontend/ — Vite + React chat UI
- skills/testing/ — test suites (ofbiz-agents, ofbiz-mcp, ofbiz-frontend)

## Quick start

### Prerequisites

- Python 3.11+ (py -3 on Windows)
- Node.js >= 22.22 (frontend)
- Redis and Qdrant running (agent memory/checkpointer)
- Access to an OFBiz instance

### Configure environment

Create a .env (or export variables) with at least:

```env
# Agent
REDIS_URL=redis://localhost:6379/0
QDRANT_URL=http://localhost:6333
AGENT_MODEL=anthropic:claude-sonnet-4-5
OFBIZ_BASE_URL=https://your-ofbiz-host
OFBIZ_API_KEY=...

# MCP server
OFBIZ_USERNAME=...
OFBIZ_PASSWORD=...
# or: OFBIZ_TOKEN=...
MCP_HOST=127.0.0.1
MCP_PORT=8000
```

### Run

```powershell
# MCP server
cd ofbiz-mcp
uvicorn src.apiserver.server:app --host 127.0.0.1 --port 8000

# Agent API
cd agents/orders
py -3 server.py

# Frontend
cd ofbiz-agent-frontend
npm install
npm run dev
```

Set MCP_SERVER_URL explicitly for end-to-end runs (the agent default may differ from the MCP server port/mount).

## Tests

```powershell
# Core suites (unittest runners)
py -3 skills/testing/ofbiz-agents/tests/run.py
py -3 skills/testing/ofbiz-mcp/tests/run.py
py -3 skills/testing/ofbiz-purchaseorder/tests/run.py

# Offline mocked API contracts for all 13 domain agents
py -3 -m pytest skills/testing/ofbiz-domain-api -q

# Per-domain offline suites (run one at a time; shared tests/ package names
# prevent a single combined pytest invocation)
py -3 -m pytest skills/testing/ofbiz-accounting -q
py -3 -m pytest skills/testing/ofbiz-content -q
py -3 -m pytest skills/testing/ofbiz-facility_inventory -q
py -3 -m pytest skills/testing/ofbiz-marketing -q
py -3 -m pytest skills/testing/ofbiz-humanres -q
py -3 -m pytest skills/testing/ofbiz-other -q
py -3 -m pytest skills/testing/ofbiz-party -q
py -3 -m pytest skills/testing/ofbiz-product -q
py -3 -m pytest skills/testing/ofbiz-security -q
py -3 -m pytest skills/testing/ofbiz-shipment -q
py -3 -m pytest skills/testing/ofbiz-workeffort -q

cd ofbiz-agent-frontend; npm test
```

See AGENTS.md for repo conventions and runtime gotchas.

## Docker deployment

The stack is defined in `compose.yaml`. Application services publish the exact
port declared by their own server/module (no host-to-container port remapping):

- agents: orders 8089, purchaseorder 8090, accounting 8091, shipment 8092,
  facility_inventory 8093, party 8094, product 8095, marketing 8096, humanres
  8097, content 8098, security 8099, other 8100, workeffort 8101
- ofbiz-mcp 8000 (`python -m src.ofbizmcp`)
- ofbiz-agent-frontend 5173
- ofbiz-knowledge 8086
- Redis 6379 (redis-stack with RediSearch), Qdrant 6333/6334

Each agent starts as a module: `python -m server`.

```powershell
docker compose build
docker compose up -d
docker compose ps
```

The Compose stack uses the real host services through `host.docker.internal` and
the configured OpenShift OFBiz route:

- OFBiz: `OFBIZ_BASE_URL` (default in `compose.yaml` is the live OpenShift route;
  reached by `ofbiz-mcp`, never directly by agents)
- System One / LiquidAI decision model: `http://host.docker.internal:9931/v1/systemone`
- LiteLLM proxy: `http://host.docker.internal:4000/v1`
- PostgreSQL used by MCP knowledge tooling: `POSTGRES_DSN` (set credentials via
  environment, e.g. `postgresql://<user>:<password>@host.docker.internal:5432/ofbiz`)

No mock-service or containerized Postgres images are part of this stack. Start the
host services (or port-forward Postgres to `localhost:5432`) before
`docker compose up -d` if they are not already running.

### Live endpoint tests

Every `agents/<domain>/tests/test_api_live.py` suite authenticates with the
base64 Basic token for `admin`/`ofbiz`, validates the access token through a
domain `/chat` business prompt, then refreshes an expired access token with the
refresh token via `/refresh`.

```powershell
$env:RUN_LIVE_API_TESTS=1
py -3 -m pytest agents/accounting/tests/test_api_live.py -q
py -3 -m pytest agents/orders/tests/test_api_live.py -q
# ... repeat for each domain
```

### Opt-in live DeepEval

```powershell
$env:RUN_AGENT_EVALS = "1"
$env:DEEPEVAL_MAX_CASES = "1"   # optional limit
$env:PYTHONUTF8 = "1"           # required on Windows for deepagents ripgrep
py -3 -m pytest agents/orders/tests/test_deepeval.py -q -s
py -3 -m pytest agents/accounting/tests/test_deepeval.py -q -s
```

The judge defaults to `openai/lms-gemma-4-12b` through the local LiteLLM proxy
(`DEEPEVAL_BASE_URL`, default `http://127.0.0.1:4000`).

## Git remote management

This repo is intended to track https://github.com/lsameerdheen/ofbizassitance.git.

Recommended (avoids storing tokens in .git/config):

```powershell
# Use Git Credential Manager or a per-session env var
C:\Users\ameer\AppData\Local\Microsoft\WindowsApps\Microsoft.PowerShell_8wekyb3d8bbwe;C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.9\bin;C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.9\libnvvp;C:\Program Files\Microsoft HPC Pack 2008 R2\Bin\;C:\Windows\system32;C:\Windows;C:\Windows\System32\Wbem;C:\Windows\System32\WindowsPowerShell\v1.0\;C:\Windows\System32\OpenSSH\;C:\Program Files (x86)\Intel\Intel(R) Management Engine Components\DAL;C:\Program Files\Intel\Intel(R) Management Engine Components\DAL;C:\Program Files\dotnet\;C:\Program Files (x86)\NVIDIA Corporation\PhysX\Common;C:\WINDOWS\system32;C:\WINDOWS;C:\WINDOWS\System32\Wbem;C:\WINDOWS\System32\WindowsPowerShell\v1.0\;C:\WINDOWS\System32\OpenSSH\;C:\Program Files\NVIDIA Corporation\NVIDIA app\NvDLISR;C:\Program Files\NVIDIA Corporation\Nsight Compute 2025.2.1\;C:\Program Files\Docker\Docker\resources\bin;C:\ProgramData\chocolatey\bin;D:\workspace\softwares\pyenv-win\bin\;C:\Program Files\GitHub CLI\;C:\Program Files\Freefall\bin;C:\Users\ameer\AppData\Local\hermes\bin;C:\Users\ameer\.pyenv\pyenv-win\bin;C:\Users\ameer\.pyenv\pyenv-win\shims;C:\Users\ameer\.cargo\bin;C:\Program Files\Microsoft HPC Pack 2008 R2\Bin\;C:\Windows\system32;C:\Windows;C:\Windows\System32\Wbem;C:\Windows\System32\WindowsPowerShell\v1.0\;C:\Windows\System32\OpenSSH\;C:\Program Files\MATLAB\R2012b\runtime\win64;C:\Program Files\MATLAB\R2012b\bin;C:\Users\ameer\AppData\Local\Microsoft\WindowsApps;c:\FullProf_Suite;C:\WINDOWS\system32\config\systemprofile\AppData\Local\Microsoft\WindowsApps;C:\Users\ameer\AppData\Local\Programs\Ollama;C:\Program Files\Lens\resources\cli\bin;C:\Users\ameer\.lmstudio\bin;C:\ProgramData\chocolatey\bin = C:\Users\ameer\AppData\Local\Microsoft\WindowsApps\Microsoft.PowerShell_8wekyb3d8bbwe;C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.9\bin;C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.9\libnvvp;C:\Program Files\Microsoft HPC Pack 2008 R2\Bin\;C:\Windows\system32;C:\Windows;C:\Windows\System32\Wbem;C:\Windows\System32\WindowsPowerShell\v1.0\;C:\Windows\System32\OpenSSH\;C:\Program Files (x86)\Intel\Intel(R) Management Engine Components\DAL;C:\Program Files\Intel\Intel(R) Management Engine Components\DAL;C:\Program Files\dotnet\;C:\Program Files (x86)\NVIDIA Corporation\PhysX\Common;C:\WINDOWS\system32;C:\WINDOWS;C:\WINDOWS\System32\Wbem;C:\WINDOWS\System32\WindowsPowerShell\v1.0\;C:\WINDOWS\System32\OpenSSH\;C:\Program Files\NVIDIA Corporation\NVIDIA app\NvDLISR;C:\Program Files\NVIDIA Corporation\Nsight Compute 2025.2.1\;C:\Program Files\Docker\Docker\resources\bin;C:\ProgramData\chocolatey\bin;D:\workspace\softwares\pyenv-win\bin\;C:\Program Files\GitHub CLI\;C:\Program Files\Freefall\bin;C:\Users\ameer\AppData\Local\hermes\bin;C:\Users\ameer\.pyenv\pyenv-win\bin;C:\Users\ameer\.pyenv\pyenv-win\shims;C:\Users\ameer\.cargo\bin;C:\Program Files\Microsoft HPC Pack 2008 R2\Bin\;C:\Windows\system32;C:\Windows;C:\Windows\System32\Wbem;C:\Windows\System32\WindowsPowerShell\v1.0\;C:\Windows\System32\OpenSSH\;C:\Program Files\MATLAB\R2012b\runtime\win64;C:\Program Files\MATLAB\R2012b\bin;C:\Users\ameer\AppData\Local\Microsoft\WindowsApps;c:\FullProf_Suite;C:\WINDOWS\system32\config\systemprofile\AppData\Local\Microsoft\WindowsApps;C:\Users\ameer\AppData\Local\Programs\Ollama;C:\Program Files\Lens\resources\cli\bin;C:\Users\ameer\.lmstudio\bin;C:\ProgramData\chocolatey\bin + ";D:\workspace\softwares\PortableGit\bin\"
git remote set-url origin https://github.com/lsameerdheen/ofbizassitance.git
git push -u origin master
# When prompted, authenticate with your GitHub username and a PAT (or use GCM)
```

If you must use a PAT non-interactively, prefer an environment variable and do not commit it:

```powershell
$env:GH_PAT = "<your-pat>"
git remote set-url origin "https://$env:GH_PAT@github.com/lsameerdheen/ofbizassitance.git"
git push -u origin master
git remote set-url origin https://github.com/lsameerdheen/ofbizassitance.git  # scrub token from local config
```

Never commit .env, tokens, or private keys. See .gitignore.
