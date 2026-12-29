"""OFBiz connection configuration shared by the MCP servers.

OFBIZ_MODE selects between two configurations:

* ``local`` (default): keeps the existing localhost defaults for development.
* ``remote``: requires ``OFBIZ_BASE_URL`` and reads credentials from
  ``OFBIZ_USER`` (or ``OFBIZ_USERNAME``) + ``OFBIZ_PASSWORD``, or ``OFBIZ_TOKEN``.

All paths, timeouts and TLS settings remain overridable through their existing
``OFBIZ_*`` environment variables.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

LOCAL_BASE_URL = "https://localhost:8443"
LOCAL_TOKEN_PATH = "/rest/auth/token"
REMOTE_TOKEN_PATH = "/rest/auth/api/token"
LOCAL_EXECUTE_PATH = "/rest/services/executeAnyOfbizService"
REMOTE_EXECUTE_PATH = "/rest/api/execute"


def _env(*names: str, default: str = "") -> str:
    for name in names:
        value = os.environ.get(name, "").strip()
        if value:
            return value
    return default


@dataclass(frozen=True)
class OFBizConfig:
    mode: str
    base_url: str
    token_path: str
    execute_path: str
    username: str
    password: str
    token: str
    timeout: float
    verify_ssl: bool
    ca_bundle: str
    api_key: str
    postgres_dsn: str

    @property
    def has_credentials(self) -> bool:
        return bool(self.token or (self.username and self.password))


def load_config() -> OFBizConfig:
    """Read OFBiz settings from the environment, failing fast in remote mode."""
    mode = _env("OFBIZ_MODE", default="local").lower()
    if mode not in ("local", "remote"):
        raise RuntimeError(
            f"Invalid OFBIZ_MODE={mode!r}; expected 'local' or 'remote'."
        )

    default_base = "" if mode == "remote" else LOCAL_BASE_URL
    base_url = _env("OFBIZ_BASE_URL", default=default_base).rstrip("/")
    if mode == "remote" and not base_url:
        raise RuntimeError(
            "OFBIZ_MODE=remote requires OFBIZ_BASE_URL to point at the remote "
            "OFBiz instance (e.g. https://ofbiz-https-...). Set OFBIZ_BASE_URL "
            "together with OFBIZ_USER/OFBIZ_USERNAME + OFBIZ_PASSWORD or OFBIZ_TOKEN."
        )
    base_url = base_url or LOCAL_BASE_URL

    default_token_path = (
        REMOTE_TOKEN_PATH if mode == "remote" else LOCAL_TOKEN_PATH
    )
    verify = _env("OFBIZ_VERIFY_SSL", default="true").lower() not in (
        "false", "0", "no"
    )

    return OFBizConfig(
        mode=mode,
        base_url=base_url,
        token_path=_env("OFBIZ_TOKEN_PATH", default=default_token_path),
        execute_path=_env(
            "OFBIZ_EXECUTE_PATH",
            default=REMOTE_EXECUTE_PATH if mode == "remote" else LOCAL_EXECUTE_PATH,
        ),
        username=_env("OFBIZ_USER", "OFBIZ_USERNAME"),
        password=os.environ.get("OFBIZ_PASSWORD", ""),
        token=_env("OFBIZ_TOKEN"),
        timeout=float(_env("OFBIZ_TIMEOUT", default="60")),
        verify_ssl=verify,
        ca_bundle=_env("OFBIZ_CA_BUNDLE"),
        api_key=_env("OFBIZ_API_KEY"),
        postgres_dsn=_env(
            "POSTGRES_DSN",
            default="postgresql://ofbiz:ofbiz@localhost:5432/ofbiz",
        ),
    )
