# ---------- build ----------
# Build context is the repository root.
FROM node:22-alpine AS builder
WORKDIR /app
COPY ofbiz-agent-frontend/package*.json ./
RUN npm install --no-audit --no-fund
COPY ofbiz-agent-frontend/ ./
RUN npm run build

# ---------- runtime ----------
FROM nginx:1.27-alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY docker/nginx.main.conf /etc/nginx/nginx.conf
COPY ofbiz-agent-frontend/nginx.conf /etc/nginx/conf.d/default.conf
COPY ofbiz-agent-frontend/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh && chmod -R a+rwX /usr/share/nginx/html /etc/nginx/conf.d/default.conf
EXPOSE 5173
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD wget -q -O /dev/null http://127.0.0.1:5173/healthz || exit 1
ENTRYPOINT ["/entrypoint.sh"]
