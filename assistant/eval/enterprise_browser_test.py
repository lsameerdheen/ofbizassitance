"""Live browser validation of the 7 enterprise capabilities against the
deployed frontend. All browser API traffic must remain on the assistant.

Usage:
    py -3 assistant/eval/enterprise_browser_test.py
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

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173").rstrip("/")
ASSISTANT_ORIGIN = os.getenv("ASSISTANT_URL", "http://localhost:8087").rstrip("/")
OUT_DIR = Path(__file__).resolve().parent


def _chrome_path() -> str:
    for p in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ):
        if os.path.exists(p):
            return p
    raise RuntimeError("No installed Chrome/Edge binary found for Playwright")


def main() -> int:
    api_calls: list[dict[str, Any]] = []
    checks: list[dict[str, Any]] = []

    def check(name: str, ok: bool, detail: str = "") -> None:
        checks.append({"name": name, "passed": bool(ok), "detail": detail})
        print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" :: {detail[:180]}" if detail else ""))

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, executable_path=_chrome_path(), args=["--no-sandbox"])
        context = browser.new_context(viewport={"width": 1440, "height": 960}, accept_downloads=True)
        page = context.new_page()

        def record_request(req: Any) -> None:
            url = req.url
            if any(path in url for path in ("/auth", "/refresh", "/chat")):
                api_calls.append({"method": req.method, "url": url})

        # Stub speech APIs in Chromium so TTS consent can be exercised safely.
        page.add_init_script("""
            window.__spoken = [];
            window.SpeechSynthesisUtterance = function (text) { this.text = text; };
            const synth = window.speechSynthesis;
            if (synth) {
              synth.speak = (u) => { window.__spoken.push(String(u && u.text || '')); };
              synth.cancel = () => {};
            }
        """)
        page.on("request", record_request)
        page.goto(FRONTEND_URL, wait_until="domcontentloaded", timeout=60_000)
        page.wait_for_selector("text=OFBiz AI Agent Portal", timeout=30_000)

        page.get_by_role("button", name="Start Authendicated Session").click()
        page.wait_for_selector("text=Session:", timeout=60_000)
        check("browser_login_via_assistant", True, f"logged in at {FRONTEND_URL}")

        # Capability 4: proactive alerts through Enterprise Hub
        page.get_by_role("button", name="Enterprise Hub").click()
        page.get_by_role("button", name="Check Alerts Now").click()
        page.wait_for_selector("text=Shipment 9998 is SHIPMENT_INPUT", timeout=120_000)
        check("4_proactive_alerts_ui", True, "live OFBiz alert displayed in Enterprise Hub")
        page.get_by_role("button", name="Close").click()
        page.wait_for_selector("text=Proactive OFBiz digest:", timeout=15_000)
        check("4_proactive_digest_banner_ui", True, "proactive digest banner displayed in chat")

        # Capability 3: role scoping selector + write confirmation setting
        page.get_by_label("Assistant role").select_option("viewer")
        page.get_by_label("Require confirmation for writes").check()
        check("3_role_and_write_gate_controls", True, "viewer role + require confirmation selected")
        page.get_by_label("Assistant role").select_option("admin")
        page.get_by_label("Require confirmation for writes").uncheck()

        # Capability 1: confirmation gate preview + discard (no OFBiz mutation)
        composer = page.get_by_placeholder("Ask OFBiz assistant...")
        composer.fill("Cancel order DEMO10090")
        composer.locator("xpath=ancestor::form").get_by_role("button", name="Send").click()
        page.get_by_role("button", name="Discard").wait_for(timeout=180_000)
        page.wait_for_selector("text=Confirm Destructive Action", timeout=15_000)
        check("1_action_confirmation_preview_ui", True, "destructive action preview shown before execution")
        page.get_by_role("button", name="Discard").click()
        page.wait_for_selector("text=Action discarded.", timeout=120_000)
        check("1_action_confirmation_discard_ui", True, "discarded without executing in OFBiz")

        # Capability 2: audit trail & citations + transcript download
        page.locator("summary", has_text="Audit trail & citations").last.click()
        check("2_audit_citations_ui", page.get_by_text("Request:").count() > 0, "citations expanded in chat")
        with page.expect_download(timeout=15_000) as dl:
            page.get_by_role("button", name="Transcript").click()
        download = dl.value
        download.save_as(str(OUT_DIR / "enterprise_transcript.md"))
        check("2_transcript_download_ui", download.suggested_filename.endswith(".md"), download.suggested_filename)

        # Capability 7: feedback + analytics + saved templates
        page.get_by_role("button", name="Yes", exact=True).last.click()
        page.wait_for_selector("text=your feedback was recorded", timeout=120_000)
        check("7_feedback_ui", True, "feedback command persisted")
        page.get_by_role("button", name="Save as template").last.click()
        page.get_by_role("button", name="Enterprise Hub").click()
        hub = page.get_by_role("dialog", name="Enterprise Hub")
        hub.locator("button", has_text="Templates").first.click()
        check("7_saved_templates_ui", hub.get_by_role("button", name="Run", exact=True).count() > 0, "saved template listed")
        hub.locator("button", has_text="Analytics").first.click()
        hub.get_by_role("button", name="Refresh").click()
        page.wait_for_selector("text=Domain distribution", timeout=120_000)
        check("7_analytics_ui", True, "usage analytics rendered")
        page.get_by_role("button", name="Close").click()

        # Capability 6: ticket queue
        page.get_by_role("button", name="Enterprise Hub").click()
        hub = page.get_by_role("dialog", name="Enterprise Hub")
        hub.locator("button", has_text="Tickets").first.click()
        check("6_ticket_queue_ui", hub.get_by_text("handoff queue").count() > 0 or hub.get_by_text("No tickets").count() > 0, "ticket queue accessible")

        page.screenshot(path=str(OUT_DIR / "enterprise_capabilities.png"), full_page=True)
        browser.close()

    non_assistant = [c for c in api_calls if not c["url"].startswith(ASSISTANT_ORIGIN)]
    check("assistant_only_browser_routing", len(non_assistant) == 0, f"{len(api_calls)} assistant calls, {len(non_assistant)} other calls")
    passed = sum(1 for c in checks if c["passed"])
    report = {
        "passed": passed, "total": len(checks), "assistant_calls": len(api_calls),
        "non_assistant_calls": len(non_assistant), "checks": checks,
    }
    (OUT_DIR / "enterprise_browser_result.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Enterprise browser test: {passed}/{len(checks)} passed; non-assistant calls={len(non_assistant)}")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
