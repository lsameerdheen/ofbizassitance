# OpenShift Connection, Secret Map & Keys

## Connection Setup (Shell Env Only — Never in `.env` or Secrets)
If `$OC_TOKEN` or `$OC_SERVER` is unset, prompt the user:
```text
OpenShift login required. Please enter:
 - OC_TOKEN (masked)
 - OC_SERVER (e.g., https://api.<cluster>.p1.openshiftapps.com:6443)
```
Log in and derive defaults if unset:
```bash
oc login --token="$OC_TOKEN" --server="$OC_SERVER"
export OC_NAMESPACE="${OC_NAMESPACE:-${OC_PROJECT:-ofbiz-assistant}}"
oc project "$OC_NAMESPACE" || oc new-project "$OC_NAMESPACE"
export OC_IMAGE_REGISTRY="${OC_IMAGE_REGISTRY:-image-registry.openshift-image-registry.svc:5000}"
```

## Secret Map (`openshift/secrets.yaml` — Single Source of Truth)
| Secret Name | Pod-Side Keys | Consumed By |
|---|---|---|
| `ofbiz-db-secret` | `POSTGRES_USER`, `POSTGRES_PASSWORD` | `postgres`, `ofbiz` |
| `ofbiz-app-secret` | `OFBIZ_USER`, `OFBIZ_PASSWORD` | `ofbiz-mcp`, `assistant`, `domain-agents` |
| `redis-secret` | `REDIS_PASSWORD` | `redis`, `assistant`, `ofbiz-mcp`, `domain-agents` |
| `qdrant-secret` | `QDRANT_API_KEY` | `qdrant`, `ofbiz-knowledge`, `assistant` |
| `systemone-secret` | `SYSTEMONE_API_KEY` | `assistant`, `domain-agents` |
| `litellm-secret` | `UI_USERNAME`, `UI_PASSWORD`, `LITELLM_MASTER_KEY`, `NVIDIA_API_KEY`, `PRISMA_HEALTH_WATCHDOG_ENABLED`, `USE_PRISMA_MIGRATE`, `DISABLE_SCHEMA_UPDATE`, `PYTHONUTF8` | `litellm` |

## Verification (Key Names Only — Never Print Values)
```bash
for s in ofbiz-db-secret ofbiz-app-secret redis-secret qdrant-secret systemone-secret litellm-secret; do
  echo "== $s =="
  oc get secret "$s" -n "$OC_NAMESPACE" -o jsonpath='{.data}' | tr ',' '
' | cut -d: -f1
done
```
Stop if any placeholder (`REPLACE_ME`, `CHANGE`, `TBD`) remains.
