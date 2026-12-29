#!/bin/sh
# Generates /usr/share/nginx/html/config.js from container environment variables
# so the static React bundle can reach the deployed OpenShift services.
set -e

CONFIG_FILE=/usr/share/nginx/html/config.js

json_escape() {
  printf '%s' "$1" | sed 's/\\/\\\\/g; s/"/\\"/g'
}

AGENTS_JSON=""
for domain in orders accounting shipment facility_inventory party product marketing humanres content security workeffort other purchaseorder; do
  var_name=$(printf 'AGENT_%s_URL' "$domain" | tr '[:lower:]' '[:upper:]')
  eval "value=\${$var_name:-}"
  if [ -n "$value" ]; then
    [ -n "$AGENTS_JSON" ] && AGENTS_JSON="$AGENTS_JSON,"
    AGENTS_JSON="$AGENTS_JSON\"$domain\":\"$(json_escape "$value")\""
  fi
done

cat > "$CONFIG_FILE" <<EOF
window.__OFBIZ_CONFIG__ = {
  agentUrlTemplate: "$(json_escape "${AGENT_URL_TEMPLATE:-}")",
  agents: {${AGENTS_JSON}},
  mcpServerUrl: "$(json_escape "${MCP_SERVER_URL:-}")",
  knowledgeMcpUrl: "$(json_escape "${KNOWLEDGE_MCP_URL:-}")",
  litellmProxyUrl: "$(json_escape "${LITELLM_PROXY_URL:-}")",
  litellmModel: "$(json_escape "${LITELLM_MODEL:-lms-nvidia-nims}")",
  ofbizBaseUrl: "$(json_escape "${OFBIZ_BASE_URL:-}")"
};
EOF

exec nginx -g 'daemon off;'
