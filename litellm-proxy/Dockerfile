FROM ghcr.io/berriai/litellm:main-stable

COPY litellm-proxy/config.yaml /app/config.yaml

ENV LITELLM_CONFIG=/app/config.yaml \
    LITELLM_LOG=INFO

EXPOSE 4000

HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=5 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:4000/health/liveliness', timeout=3)" || exit 1

CMD ["--config", "/app/config.yaml", "--port", "4000", "--host", "0.0.0.0"]
