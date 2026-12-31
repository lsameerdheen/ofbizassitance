# Repositories & Prerequisites (Local Docker)

## Source Repositories (GitHub Only — Never Use Local Host Paths)
| Repo | URL | Branch | Contents |
|---|---|---|---|
| **erp** | `github.com/lsameerdheen/erp` | `MSM` | OFBiz framework (`framework/`, `applications/`, `gradlew`, etc.) |
| **ofbizassitance** | `github.com/lsameerdheen/ofbizassitance` | `master` | `agents/<domain>/`, `ofbiz-agent-frontend/`, `ofbiz-mcp/`, `ofbiz-knowledge/`, `assistant/` |

### Clone / Update Commands
Clone with `$GITHUB_PAT` over HTTPS into a fresh working directory (e.g., `deploy/local/`):
```bash
git clone -b MSM    https://x-access-token:$GITHUB_PAT@github.com/lsameerdheen/erp.git
git clone -b master https://x-access-token:$GITHUB_PAT@github.com/lsameerdheen/ofbizassitance.git
```
Always pull latest before building:
```bash
git pull --ff-only
```

## Prerequisites Check
- `git` available; both GitHub repositories accessible; `$GITHUB_PAT` available in env or prompt.
- `docker` engine running; `docker compose` (v2) available.
- `nvidia-container-toolkit` + GPU only if the `llama` container will use CUDA (otherwise use CPU fallback).
- No host Java, Node.js, or `gradlew` required (runs strictly inside containers).
- `.env` present with all required pod-side keys non-empty.
- **No OpenShift (`oc`, `OC_TOKEN`, `OC_SERVER`) values needed.**
