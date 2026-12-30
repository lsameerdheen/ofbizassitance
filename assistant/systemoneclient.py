"""System One client for OFBiz Assistant.
Connects to the decision model and returns the parsed result.
"""
from __future__ import annotations

import json
import os
from typing import Any

import requests

from .config import CONFIG


def process_request(state: str, questions: dict[str, Any]) -> dict[str, Any]:
    """Call System One/Jev decision model. Returns parsed response dict or raises."""
    payload = {
        "model": CONFIG.systemone_model,
        "state": state,
        "questions": questions,
    }
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {CONFIG.systemone_api_key}",
    }
    response = requests.post(
        CONFIG.systemone_api_url,
        headers=headers,
        json=payload,
        timeout=CONFIG.systemone_timeout,
    )
    response.raise_for_status()
    result = response.json()
    return result


def choice(result: dict, name: str) -> tuple[str, float]:
    a = (result.get("answers") or {}).get(name, {})
    return a.get("choice", ""), float(a.get("confidence", 0.0) or 0.0)


def noul(result: dict, name: str) -> float:
    a = (result.get("answers") or {}).get(name, {})
    return float(a.get("noul", 0.0) or 0.0)


def score(result: dict, name: str) -> float:
    a = (result.get("answers") or {}).get(name, {})
    return float(a.get("score", 0.0) or 0.0)
