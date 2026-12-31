#!/bin/sh
# Generates /usr/share/nginx/html/config.js with the assistant-only endpoint.
# Domain routing is performed inside the assistant service, never in the browser.
set -e

CONFIG_FILE=/usr/share/nginx/html/config.js

json_escape() {
  printf '%s' "$1" | sed 's/\\/\\\\/g; s/"/\\"/g'
}

cat > "$CONFIG_FILE" <<EOF
window.__OFBIZ_CONFIG__ = {
  assistantUrl: "$(json_escape "${ASSISTANT_URL:-http://localhost:8087}")"
};
EOF

exec nginx -g 'daemon off;'
