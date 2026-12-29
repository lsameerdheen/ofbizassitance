# OpenShift deployment scaffolding

All workloads run in namespace `ameerdeen-dev`. Builds use binary Docker
BuildConfigs (`oc start-build bc/<name> --from-dir=.`) and push into the
cluster-internal image registry (`image-registry.openshift-image-registry.svc:5000`).

## Secrets

```sh
oc create secret generic litellm-proxy-secret \
  --from-literal=LITELLM_MASTER_KEY=<generated-key>
oc create secret generic ofbiz-mcp-secret \
  --from-literal=OFBIZ_USER=admin --from-literal=OFBIZ_PASSWORD=<password>
```

## Render manifests

```sh
py -3 openshift/render.py
oc apply -f openshift/infra.yaml
oc apply -f openshift/mcp.yaml
oc apply -f openshift/litellm-proxy.yaml
oc apply -f openshift/frontend.yaml
oc apply -f openshift/agents.yaml
```

## Builds

```sh
for bc in ofbiz-knowledge ofbiz-mcp litellm-proxy ofbiz-agent-frontend \
  ofbiz-agent-orders ofbiz-agent-accounting ofbiz-agent-shipment \
  ofbiz-agent-facility-inventory ofbiz-agent-party ofbiz-agent-product \
  ofbiz-agent-marketing ofbiz-agent-humanres ofbiz-agent-content \
  ofbiz-agent-security ofbiz-agent-other ofbiz-agent-workeffort \
  ofbiz-agent-purchaseorder; do
  oc start-build bc/$bc --from-dir=.
done
```

## OFBIZ_MODE

`ofbiz-mcp/src/apiserver/ofbiz_mcp/config.py` reads `OFBIZ_MODE`:

- `local` (default): keeps `https://localhost:8443` and `/rest/auth/token`.
- `remote`: requires `OFBIZ_BASE_URL` (fails fast otherwise), uses `OFBIZ_USER`
  (or `OFBIZ_USERNAME`) + `OFBIZ_PASSWORD` or `OFBIZ_TOKEN`, and defaults
  `OFBIZ_TOKEN_PATH` to `/rest/auth/api/token`.

## Frontend runtime configuration

`ofbiz-agent-frontend/entrypoint.sh` renders `/config.js` at container startup
from `AGENT_URL_TEMPLATE` (supports `{port}`, `{domain}`, `{domain-slug}`),
optional per-domain `AGENT_<DOMAIN>_URL` overrides, `MCP_SERVER_URL`,
`KNOWLEDGE_MCP_URL`, `LITELLM_PROXY_URL`, `LITELLM_MODEL` and `OFBIZ_BASE_URL`.
