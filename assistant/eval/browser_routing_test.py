"""Browser-based routing test against the deployed frontend (localhost:5173).

Uses Playwright with the installed Google Chrome/Edge binary (no browser
download required). Verifies that the UI:

  * calls ONLY the assistant service (/auth, /chat), never domain agents;
  * logs in with OFBiz username/password and passes the token to /chat;
  * routes the shipment-delay complaint for order #10024 to the shipment
    domain agent via the assistant;
  * answers other domain queries through the same assistant endpoint.

Usage:
    py -3 assistant/eval/browser_routing_test.py
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

from playwright.sync_api import sync_playwright

os.environ.setdefault("OFBIZ_USER", "admin")
os.environ.setdefault("OFBIZ_PASSWORD", "ofbiz")
os.environ.setdefault("ASSISTANT_URL", "http://localhost:8087")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173").rstrip("/")
ASSISTANT_URL = os.getenv("ASSISTANT_URL", "http://localhost:8087").rstrip("/")
OFBIZ_USER = os.getenv("OFBIZ_USER", "admin")
OFBIZ_PASSWORD = os.getenv("OFBIZ_PASSWORD", "ofbiz")
OUT_DIR = Path(__file__).resolve().parent

SHIPMENT_DELAY_QUERY = (
    "I am deeply disappointed with the shipment delay for order #10024. "
    "Your system says I can click here to initiate a return, but I am NOT asking for a refund yet. "
    "I just want to know if my replacement parts can be expedited, although if that is impossible, "
    "I might have to cancel the entire contract entirely. Please advise immediately."
)

BROWSER_CASES = [
    ("shipment_delay_order_10024", SHIPMENT_DELAY_QUERY, "shipment"),
    ("pending_ar", "Show pending accounts receivable invoices", "accounting"),
    ("inventory_backorder", "Check inventory reservations and possible backorders", "facility_inventory"),
]


def _chrome_path() -> str:
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    raise RuntimeError("No installed Chrome/Edge binary found for Playwright")


def main() -> int:
    api_calls: list[dict[str, Any]] = []
    results: list[dict[str, Any]] = []

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, executable_path=_chrome_path(), args=["--no-sandbox"])
        context = browser.new_context(viewport={"width": 1400, "height": 900})
        page = context.new_page()

        def record_request(req: Any) -> None:
            url = req.url
            if "/auth" in url or "/chat" in url or "/refresh" in url:
                api_calls.append({"method": req.method, "url": url})

        page.on("request", record_request)
        page.goto(FRONTEND_URL, wait_until="domcontentloaded", timeout=60_000)
        page.wait_for_selector("text=OFBiz AI Agent Portal", timeout=30_000)
        print("LOGIN PAGE: loaded", FRONTEND_URL)
        print("CONFIG:", page.locator("text=http://localhost:8087").first.inner_text())

        page.get_by_placeholder("e.g., admin").fill(OFBIZ_USER)
        page.get_by_placeholder("Enter OFBiz password").fill(OFBIZ_PASSWORD)
        page.get_by_role("button", name="Start Authendicated Session").click()
        page.wait_for_selector("text=OFBiz Assistant Portal", timeout=45_000)
        print("LOGIN: authenticated session started")
        assert any(c["url"].startswith(ASSISTANT_URL + "/auth") for c in api_calls), "browser did not call assistant /auth"

        for name, query, expected_domain in BROWSER_CASES:
            # Structured attribute/data popups are modal; dismiss before typing in the composer.
            while page.get_by_role("dialog").count():
                page.get_by_role("dialog").get_by_role("button", name="Close").click()
            before = len(api_calls)
            badges_before = page.locator("text=Routed via Assistant").count()
            page.get_by_placeholder("Ask OFBiz assistant...").fill(query)
            page.get_by_role("button", name="Send").click()
            # Wait for a NEW assistant route badge appended to the newest reply.
            page.wait_for_function(
                "(n) => document.querySelectorAll('div').length >= 0 && "
                "Array.from(document.querySelectorAll('div')).filter(d => "
                "d.children.length === 0 && d.textContent.includes('Routed via Assistant')).length > n",
                arg=badges_before,
                timeout=300_000,
            )
            badge = page.locator("text=Routed via Assistant")
            route_text = badge.last.inner_text()
            # Capture the assistant message text preceding the badge.
            transcript = page.locator("div.whitespace-pre-wrap.text-sm").last.inner_text()
            chat_calls = [c for c in api_calls[before:] if c["url"].startswith(ASSISTANT_URL + "/chat")]
            passed = bool(chat_calls) and expected_domain in route_text.lower()
            results.append({
                "case": name,
                "query": query,
                "expected_domain": expected_domain,
                "route_badge": route_text,
                "reply_excerpt": transcript[:400],
                "chat_calls": len(chat_calls),
                "passed": passed,
            })
            print(f"[{'OK' if passed else 'FAIL'}] {name}: {route_text}")
            print(f"      reply: {transcript[:160].replace(chr(10), ' ')}")
            if name == "shipment_delay_order_10024":
                screenshot = OUT_DIR / "browser_shipment_delay.png"
                page.screenshot(path=str(screenshot), full_page=True)
                print("      screenshot:", screenshot)

        browser.close()

    non_assistant = [c for c in api_calls if not c["url"].startswith(ASSISTANT_URL)]
    passed = all(r["passed"] for r in results) and not non_assistant
    report = {
        "frontend_url": FRONTEND_URL,
        "assistant_url": ASSISTANT_URL,
        "api_calls": api_calls,
        "non_assistant_calls": non_assistant,
        "results": results,
        "passed": passed,
    }
    (OUT_DIR / "browser_test_result.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\nBrowser test: {sum(1 for r in results if r['passed'])}/{len(results)} cases passed; "
          f"non-assistant calls={len(non_assistant)}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
