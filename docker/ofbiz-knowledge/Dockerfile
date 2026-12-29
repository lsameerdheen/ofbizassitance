FROM nginx:1.27-alpine
COPY docker/nginx.main.conf /etc/nginx/nginx.conf
COPY docker/ofbiz-knowledge/nginx.conf /etc/nginx/conf.d/default.conf
RUN chmod a+rwX /etc/nginx/conf.d/default.conf
COPY ofbiz-knowledge /usr/share/nginx/html
EXPOSE 8086
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD wget -q -O /dev/null http://127.0.0.1:8086/healthz || exit 1
CMD ["nginx", "-g", "daemon off;"]
