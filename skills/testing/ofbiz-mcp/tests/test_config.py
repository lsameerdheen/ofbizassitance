"""Tests for OFBIZ_MODE local/remote configuration."""
from __future__ import annotations

import os
import unittest
from unittest.mock import patch

import support

support.ensure_runtime()

from ofbiz_mcp.config import load_config  # noqa: E402


class OFBizModeTests(unittest.TestCase):
    def test_local_keeps_localhost_defaults(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith("OFBIZ_")}
        with patch.dict(os.environ, env, clear=True):
            cfg = load_config()
        self.assertEqual(cfg.mode, "local")
        self.assertEqual(cfg.base_url, "https://localhost:8443")
        self.assertEqual(cfg.token_path, "/rest/auth/token")

    def test_remote_requires_base_url(self):
        env = {"OFBIZ_MODE": "remote"}
        with patch.dict(os.environ, env, clear=True):
            with self.assertRaisesRegex(RuntimeError, "OFBIZ_BASE_URL"):
                load_config()

    def test_remote_reads_user_and_password(self):
        env = {
            "OFBIZ_MODE": "remote",
            "OFBIZ_BASE_URL": "https://ofbiz.apps.example.com/",
            "OFBIZ_USER": "admin",
            "OFBIZ_PASSWORD": "secret",
        }
        with patch.dict(os.environ, env, clear=True):
            cfg = load_config()
        self.assertEqual(cfg.mode, "remote")
        self.assertEqual(cfg.base_url, "https://ofbiz.apps.example.com")
        self.assertEqual(cfg.token_path, "/rest/auth/api/token")
        self.assertEqual(cfg.execute_path, "/rest/api/execute")
        self.assertEqual(cfg.username, "admin")
        self.assertEqual(cfg.password, "secret")
        self.assertTrue(cfg.has_credentials)

    def test_invalid_mode_fails_fast(self):
        with patch.dict(os.environ, {"OFBIZ_MODE": "staging"}, clear=True):
            with self.assertRaisesRegex(RuntimeError, "OFBIZ_MODE"):
                load_config()


if __name__ == "__main__":
    unittest.main()
