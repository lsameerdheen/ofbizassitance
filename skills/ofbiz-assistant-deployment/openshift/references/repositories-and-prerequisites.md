# Repositories & Prerequisites (OpenShift)

## Source Repositories (GitHub Only — Never Use Local Host Paths)
| Repo | URL | Branch | Contents |
|---|---|---|---|
| **erp** | `github.com/lsameerdheen/erp` | `MSM` | OFBiz framework (`framework/`, `applications/`, `gradlew`, etc.) |
| **ofbizassitance** | `github.com/lsameerdheen/ofbizassitance` | `master` | `agents/<domain>/`, `ofbiz-agent-frontend/`, `ofbiz-mcp/`, `ofbiz-knowledge/`, `assistant/` |

### Clone / Update Commands
```bash
git clone -b MSM    https://x-access-token:$GITHUB_PAT@github.com/lsameerdheen/erp.git
git clone -b master https://x-access-token:$GITHUB_PAT@github.com/lsameerdheen/ofbizassitance.git
```
Always pull latest before building:
```bash
git pull --ff-only
```

## Prerequisites Check
- `oc` CLI available; `docker` available for building/pushing images; `git` available; `$GITHUB_PAT` available.
- CUDA node / GPU support only if the OpenShift `llama` task is selected.
- Default `StorageClass` available for Redis/Qdrant PVCs.
- `$OC_TOKEN` and `$OC_SERVER` present in shell env (or prompted).
- `openshift/secrets.yaml` prepared from `assets/secrets.yaml.template`.
