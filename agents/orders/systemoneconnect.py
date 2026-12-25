# systemoneconenct.py
import json
import os
import requests
from typing import Any

SYSTEMONE_API_URL = os.getenv("SYSTEMONE_API_URL", "http://localhost:9931/v1/systemone")
SYSTEMONE_API_KEY = os.getenv("SYSTEMONE_API_KEY", "your-api-key-here")
SYSTEMONE_MODEL = os.getenv("SYSTEMONE_MODEL", "laya")


def processRequest(state: str, questions: dict[str, Any]) -> dict[str, Any]:
    """Call Laya/Jev System One. Returns the parsed response dict or raises."""
    payload = {
        "model": SYSTEMONE_MODEL,
        "state": state,
        "questions": questions,
    }
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {SYSTEMONE_API_KEY}",
    }
    response = requests.post(
        SYSTEMONE_API_URL,
        headers=headers,
        json=payload,
        timeout=int(os.getenv("SYSTEMONE_TIMEOUT", "120")),
    )
    response.raise_for_status()
    result = response.json()
    print("--- SYSTEMONE Decision Result ---")
    print(json.dumps(result, indent=2))
    return result


# ---- convenience helpers for reading Jev answers --------------------------

def choice(result: dict, name: str) -> tuple[str, float]:
    """Return (chosen_label, confidence) for a `choice` question."""
    a = result.get("answers", {}).get(name, {})
    return a.get("choice", ""), float(a.get("confidence", 0.0))


def noul(result: dict, name: str) -> float:
    """Return the probability for a `noul` question."""
    a = result.get("answers", {}).get(name, {})
    return float(a.get("noul", 0.0))


def probabilities(result: dict, name: str) -> dict[str, float]:
    a = result.get("answers", {}).get(name, {})
    return a.get("probabilities", {})

def score(result: dict, name: str) -> float:
    """Return the calibrated 0–1 value for a `score` question."""
    a = result.get("answers", {}).get(name, {})
    return float(a.get("score", 0.0))