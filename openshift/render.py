"""Render OpenShift Deployment/Service/Route/BuildConfig manifests.

Run: py -3 openshift/render.py
Outputs YAML files next to this script. All images are built into the
cluster-internal image registry via binary Docker BuildConfigs.
"""
from __future__ import annotations

from pathlib import Path

HERE = Path(__file__).resolve().parent
NS = "ameerdeen-dev"
APPS = "apps.rm3.7wse.p1.openshiftapps.com"
REGISTRY = f"image-registry.openshift-image-registry.svc:5000/{NS}"
OFBIZ_ROUTE = f"https://ofbiz-https-{NS}.{APPS}"

AGENTS = [
    ("orders", "Dockerfile_order", 8089),
    ("accounting", "Dockerfile_accounting", 8091),
    ("shipment", "Dockerfile_shipment", 8092),
    ("facility_inventory", "Dockerfile_facility_inventory", 8093),
    ("party", "Dockerfile_party", 8094),
    ("product", "Dockerfile_product", 8095),
    ("marketing", "Dockerfile_marketing", 8096),
    ("humanres", "Dockerfile_humanres", 8097),
    ("content", "Dockerfile_content", 8098),
    ("security", "Dockerfile_security", 8099),
    ("other", "Dockerfile_other", 8100),
    ("workeffort", "Dockerfile_workeffort", 8101),
    ("purchaseorder", "Dockerfile_purchaseorder", 8090),
]

COMMON_LABELS = "app.kubernetes.io/part-of: ofbizassistance"


def buildconfig(name: str, dockerfile: str) -> str:
    return f"""---
apiVersion: build.openshift.io/v1
kind: BuildConfig
metadata:
  name: {name}
  namespace: {NS}
  labels:
    {COMMON_LABELS}
spec:
  source:
    type: Binary
  strategy:
    type: Docker
    dockerStrategy:
      dockerfilePath: {dockerfile}
  output:
    to:
      kind: ImageStreamTag
      name: {name}:latest
  resources:
    requests:
      cpu: 100m
      memory: 512Mi
    limits:
      cpu: "1"
      memory: 2Gi
  successfulBuildsHistoryLimit: 2
  failedBuildsHistoryLimit: 2
"""


def deployment(name: str, image: str, port: int, env: str, *, mem_limit="512Mi",
               mem_request="64Mi", cpu_limit="300m", cpu_request="10m",
               probe_path="/healthz", probe_port=None, initial_delay=60,
               period=20, http_probes=True, extra="") -> str:
    p = probe_port or port
    probes = "" if not http_probes else f"""          startupProbe:
            httpGet:
              path: {probe_path}
              port: {p}
            initialDelaySeconds: 5
            periodSeconds: 10
            failureThreshold: 30
          readinessProbe:
            httpGet:
              path: {probe_path}
              port: {p}
            initialDelaySeconds: {initial_delay}
            periodSeconds: {period}
            timeoutSeconds: 5
            failureThreshold: 3
          livenessProbe:
            httpGet:
              path: {probe_path}
              port: {p}
            initialDelaySeconds: {initial_delay + 60}
            periodSeconds: {period}
            timeoutSeconds: 5
            failureThreshold: 5
"""
    return f"""apiVersion: apps/v1
kind: Deployment
metadata:
  name: {name}
  namespace: {NS}
  labels:
    {COMMON_LABELS}
    app: {name}
spec:
  replicas: 1
  selector:
    matchLabels:
      app: {name}
  template:
    metadata:
      labels:
        app: {name}
        {COMMON_LABELS}
    spec:
      terminationGracePeriodSeconds: 30
      containers:
        - name: {name}
          image: {image}
          imagePullPolicy: Always
          ports:
            - name: http
              containerPort: {port}
              protocol: TCP
          env:
{env}
          resources:
            requests:
              cpu: {cpu_request}
              memory: {mem_request}
            limits:
              cpu: {cpu_limit}
              memory: {mem_limit}
{probes}{extra}"""


def service(name: str, port: int, target_port: int | None = None) -> str:
    return f"""---
apiVersion: v1
kind: Service
metadata:
  name: {name}
  namespace: {NS}
  labels:
    {COMMON_LABELS}
    app: {name}
spec:
  selector:
    app: {name}
  ports:
    - name: http
      port: {port}
      targetPort: {target_port or port}
      protocol: TCP
"""


def route(name: str, service_name: str, port: int) -> str:
    return f"""---
apiVersion: route.openshift.io/v1
kind: Route
metadata:
  name: {name}
  namespace: {NS}
  labels:
    {COMMON_LABELS}
spec:
  host: {name}-{NS}.{APPS}
  to:
    kind: Service
    name: {service_name}
  port:
    targetPort: http
  tls:
    termination: edge
    insecureEdgeTerminationPolicy: Redirect
  wildcardPolicy: None
"""


def env_block(values: dict[str, str], secrets: dict[str, tuple[str, str]] | None = None) -> str:
    lines = []
    for key, value in values.items():
        lines.append(f"            - name: {key}\n              value: {value!r}")
    for key, (secret, item) in (secrets or {}).items():
        lines.append(
            f"            - name: {key}\n"
            f"              valueFrom:\n"
            f"                secretKeyRef:\n"
            f"                  name: {secret}\n"
            f"                  key: {item}"
        )
    return "\n".join(lines)


def render_agents() -> str:
    docs = []
    for domain, dockerfile, port in AGENTS:
        name = f"ofbiz-agent-{domain.replace('_', '-')}"
        docs.append(buildconfig(name, f"agents/{domain}/{dockerfile}"))
        envs = {
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONUNBUFFERED": "1",
            "PORT": str(port),
            "REDIS_URL": "redis://ofbiz-redis:6379/0",
            "QDRANT_URL": "http://ofbiz-qdrant:6333",
            "QDRANT_COLLECTION": "ofbiz_docker_memories",
            "QDRANT_TIMEOUT": "60",
            "EMBEDDING_MODEL": "openai:text-embedding-3-small",
            "EMBEDDING_DIMS": "1536",
            "AGENT_MODEL": "anthropic:claude-sonnet-5",
            "AGENT_POOL_SIZE": "1",
            "MCP_BASE_URL": "http://ofbiz-mcp:8000",
            "MCP_SERVER_URL": "http://ofbiz-mcp:8000/mcp",
            "MCP_TIMEOUT": "60",
            "OFBIZ_BASE_URL": OFBIZ_ROUTE,
            "OFBIZ_API_KEY": "sk-1234567890",
            "SYSTEMONE_API_URL": "http://system-one-llama:9931/v1/systemone",
            "SYSTEMONE_API_KEY": "sk-1234567890",
            "SYSTEMONE_MODEL": "laya",
            "SYSTEMONE_TIMEOUT": "120",
            "OPENAI_API_BASE": "http://litellm-proxy:4000/v1",
            "OPENAI_BASE_URL": "http://litellm-proxy:4000/v1",
            "ANTHROPIC_API_KEY": "sk-1234567890",
            "LOG_LEVEL": "INFO",
        }
        secrets = {"OPENAI_API_KEY": ("litellm-proxy-secret", "LITELLM_MASTER_KEY")}
        docs.append("---\n" + deployment(
            name, f"{REGISTRY}/{name}:latest", port,
            env_block(envs, secrets), initial_delay=90,
        ))
        docs.append(service(name, port))
        docs.append(route(name, name, port))
    return "\n".join(docs)


def render_mcp() -> str:
    docs = [buildconfig("ofbiz-mcp", "ofbiz-mcp/Dockerfile")]
    envs = {
        "MCP_HOST": "0.0.0.0",
        "MCP_PORT": "8000",
        "PORT": "8000",
        "OFBIZ_MODE": "remote",
        "OFBIZ_BASE_URL": OFBIZ_ROUTE,
        "OFBIZ_TOKEN_PATH": "/rest/auth/api/token",
        "OFBIZ_EXECUTE_PATH": "/rest/api/execute",
        "OFBIZ_VERIFY_SSL": "false",
        "OFBIZ_TIMEOUT": "60",
        "OKF_ROOT": "/app/ofbiz-knowledge",
        "OKF_DUCKDB": "/tmp/ofbiz-okf.duckdb",
        "MCP_ALLOWED_HOSTS": ",".join([
            "ofbiz-mcp", "ofbiz-mcp:8000",
            f"ofbiz-mcp-{NS}.{APPS}",
        ]),
    }
    secrets = {
        "OFBIZ_USER": ("ofbiz-mcp-secret", "OFBIZ_USER"),
        "OFBIZ_USERNAME": ("ofbiz-mcp-secret", "OFBIZ_USER"),
        "OFBIZ_PASSWORD": ("ofbiz-mcp-secret", "OFBIZ_PASSWORD"),
    }
    docs.append("---\n" + deployment(
        "ofbiz-mcp", f"{REGISTRY}/ofbiz-mcp:latest", 8000,
        env_block(envs, secrets), mem_request="256Mi", mem_limit="1Gi",
        cpu_limit="500m", probe_path="/healthz", initial_delay=45,
    ))
    docs.append(service("ofbiz-mcp", 8000))
    docs.append(route("ofbiz-mcp", "ofbiz-mcp", 8000))
    return "\n".join(docs)


def render_frontend() -> str:
    name = "ofbiz-agent-frontend"
    docs = [buildconfig(name, "ofbiz-agent-frontend/Dockerfile")]
    envs = {
        # {domain-slug} renders e.g. facility-inventory from facility_inventory
        "AGENT_URL_TEMPLATE": f"https://ofbiz-agent-{{domain-slug}}-{NS}.{APPS}",
        "MCP_SERVER_URL": f"https://ofbiz-mcp-{NS}.{APPS}/mcp",
        "KNOWLEDGE_MCP_URL": f"https://ofbiz-knowledge-{NS}.{APPS}",
        "LITELLM_PROXY_URL": f"https://litellm-proxy-{NS}.{APPS}",
        "LITELLM_MODEL": "lms-nvidia-nims",
        "OFBIZ_BASE_URL": OFBIZ_ROUTE,
    }
    docs.append("---\n" + deployment(
        name, f"{REGISTRY}/{name}:latest", 5173,
        env_block(envs), mem_request="32Mi", mem_limit="256Mi",
        cpu_limit="200m", initial_delay=10, probe_path="/healthz",
    ))
    docs.append(service(name, 5173))
    docs.append(route(name, name, 5173))
    return "\n".join(docs)


def render_litellm() -> str:
    name = "litellm-proxy"
    docs = [buildconfig(name, "litellm-proxy/Dockerfile")]
    envs = {
        "LITELLM_CONFIG": "/app/config.yaml",
        "LITELLM_LOG": "INFO",
    }
    secrets = {"LITELLM_MASTER_KEY": ("litellm-proxy-secret", "LITELLM_MASTER_KEY")}
    docs.append("---\n" + deployment(
        name, f"{REGISTRY}/{name}:latest", 4000,
        env_block(envs, secrets), mem_request="256Mi", mem_limit="1Gi",
        cpu_limit="500m", initial_delay=30,
        probe_path="/health/liveliness",
    ))
    docs.append(service(name, 4000))
    docs.append(route(name, name, 4000))
    return "\n".join(docs)


def render_infra() -> str:
    redis_env = env_block({})
    qdrant_env = env_block({
        "QDRANT__SERVICE__HTTP_PORT": "6333",
        "QDRANT__STORAGE__STORAGE_PATH": "/tmp/qdrant/storage",
        "QDRANT__STORAGE__SNAPSHOTS_PATH": "/tmp/qdrant/snapshots",
    })
    docs = [
        "---\n" + deployment(
            "ofbiz-redis", "redis/redis-stack-server:7.2.0-v6", 6379, redis_env,
            mem_request="64Mi", mem_limit="1Gi", cpu_limit="300m",
            http_probes=False,
            extra="""          startupProbe:
            exec:
              command: ["redis-cli", "ping"]
            initialDelaySeconds: 3
            periodSeconds: 5
            failureThreshold: 10
          readinessProbe:
            exec:
              command: ["redis-cli", "ping"]
            periodSeconds: 10
          livenessProbe:
            exec:
              command: ["redis-cli", "ping"]
            periodSeconds: 20
""",
        ),
        service("ofbiz-redis", 6379),
        "---\n" + deployment(
            "ofbiz-qdrant", "qdrant/qdrant:v1.16.0", 6333, qdrant_env,
            mem_request="128Mi", mem_limit="1Gi", cpu_limit="500m",
            probe_path="/healthz", initial_delay=10,
        ),
        service("ofbiz-qdrant", 6333),
        "---\n" + deployment(
            "ofbiz-knowledge", f"{REGISTRY}/ofbiz-knowledge:latest", 8086,
            env_block({}), mem_request="16Mi", mem_limit="128Mi",
            cpu_limit="100m", initial_delay=5, probe_path="/healthz",
        ),
        service("ofbiz-knowledge", 8086),
        route("ofbiz-knowledge", "ofbiz-knowledge", 8086),
        "---\n" + buildconfig("ofbiz-knowledge", "docker/ofbiz-knowledge/Dockerfile"),
    ]
    return "\n".join(docs)


def main() -> None:
    outputs = {
        "infra.yaml": render_infra(),
        "agents.yaml": render_agents(),
        "mcp.yaml": render_mcp(),
        "frontend.yaml": render_frontend(),
        "litellm-proxy.yaml": render_litellm(),
    }
    for filename, content in outputs.items():
        (HERE / filename).write_text(content.rstrip() + "\n", encoding="utf-8")
        print(f"wrote {filename} ({len(content.splitlines())} lines)")


if __name__ == "__main__":
    main()
