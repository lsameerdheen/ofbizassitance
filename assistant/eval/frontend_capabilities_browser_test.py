"""Browser validation of the new assistant front-end capabilities.

Exercises the deployed UI (localhost:5173) against the real assistant
(localhost:8087) with Web Speech APIs stubbed inside the browser so that
speech-to-query, governance-driven auto read-aloud (no consent prompt), and
mute can be asserted deterministically. Also verifies:

  * quick operation chat buttons send their default queries;
  * structured data appears only in a subject-titled popup with filters + pagination;
  * chat bubbles contain plain English only (no raw record dumps);
  * a structured attribute form popup submits "Done..." values back to chat;
  * browser traffic remains assistant-only (/auth, /refresh, /chat).

Usage:
    py -3 assistant/eval/frontend_capabilities_browser_test.py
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
OFBIZ_USER = os.environ["OFBIZ_USER"]
OFBIZ_PASSWORD = os.environ["OFBIZ_PASSWORD"]
OUT_DIR = Path(__file__).resolve().parent

SPEECH_STUB = """
(() => {
  window.__voiceLog = { utterances: [], recognitions: [] };
  class MockUtterance {
    constructor(text) { this.text = text; window.__voiceLog.utterances.push(text); }
  }
  window.SpeechSynthesisUtterance = MockUtterance;
  // speechSynthesis itself is a read-only Window accessor in Chromium; patch its methods.
  window.speechSynthesis.speak = (u) => window.__voiceLog.utterances.push('SPOKE:' + u.text);
  window.speechSynthesis.cancel = () => window.__voiceLog.utterances.push('CANCEL');
  class MockRecognition {
    constructor() { window.__lastRecognition = this; }
    start() { window.__voiceLog.recognitions.push('START'); }
    stop() { window.__voiceLog.recognitions.push('STOP'); this.onend && this.onend(); }
    emitFinal(transcript) {
      this.onresult && this.onresult({
        resultIndex: 0,
        results: [{ 0: { transcript }, isFinal: true }],
      });
    }
  }
  window.SpeechRecognition = MockRecognition;
  window.__mockRecognition = () => {
    const r = new MockRecognition();
    window.__lastRecognition = r;
    return r;
  };
})();
"""

SHIPMENT_CLARIFY_QUERY = (
    "I am deeply disappointed with the shipment delay for order #10024. "
    "Your system says I can click here to initiate a return, but I am NOT asking for a refund yet. "
    "I just want to know if my replacement parts can be expedited, although if that is impossible, "
    "I might have to cancel the entire contract entirely. Please advise immediately."
)


def _badge_count(page: Any) -> int:
    return page.locator("text=Routed via Assistant").count()


def _wait_new_reply(page: Any, badges_before: int, min_new: int = 1) -> None:
    page.wait_for_function(
        "([n, k]) => Array.from(document.querySelectorAll('div'))"
        ".filter(d => d.children.length === 0 && d.textContent.includes('Routed via Assistant')).length >= n + k",
        arg=[badges_before, min_new],
        timeout=300_000,
    )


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
    chat_bodies: list[dict[str, Any]] = []
    checks: dict[str, bool] = {}

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, executable_path=_chrome_path(), args=["--no-sandbox"])
        context = browser.new_context(viewport={"width": 1500, "height": 1000})
        context.add_init_script(SPEECH_STUB)
        page = context.new_page()

        def record_request(req: Any) -> None:
            if any(p in req.url for p in ("/auth", "/chat", "/refresh")):
                api_calls.append({"method": req.method, "url": req.url})
                if "/chat" in req.url and req.method == "POST":
                    try:
                        chat_bodies.append(json.loads(req.post_data or "{}"))
                    except Exception:
                        chat_bodies.append({})

        page.on("request", record_request)
        page.goto(FRONTEND_URL, wait_until="domcontentloaded", timeout=60_000)
        page.wait_for_selector("text=OFBiz AI Agent Portal", timeout=30_000)
        page.get_by_placeholder("e.g., admin").fill(OFBIZ_USER)
        page.get_by_placeholder("Enter OFBiz password").fill(OFBIZ_PASSWORD)
        page.get_by_role("button", name="Start Authendicated Session").click()
        page.wait_for_selector("text=OFBiz Assistant Portal", timeout=60_000)

        # 1. Quick operation button sends its default query and opens a structured-data popup.
        page.get_by_role("button", name="Product Catalog", exact=True).click()
        page.wait_for_function(
            "() => document.querySelectorAll('div.whitespace-pre-wrap.text-sm').length > 0 && "
            "Array.from(document.querySelectorAll('div.whitespace-pre-wrap.text-sm'))"
            ".some(d => d.textContent.includes('Structured Results explorer'))",
            timeout=300_000,
        )
        checks["quick_operation_sends_default_query"] = (
            chat_bodies and chat_bodies[0]["message"] == "list the product catalog for create order"
        )
        chat_bubble_text = page.locator("div.whitespace-pre-wrap.text-sm").first.inner_text()
        checks["no_structured_records_in_chat"] = (
            "DemoCatalog" not in chat_bubble_text and "records (" not in chat_bubble_text
            and "=" not in chat_bubble_text
        )
        dialog = page.get_by_role("dialog")
        dialog.wait_for(timeout=30_000)
        title = dialog.get_by_role("heading").inner_text()
        checks["structured_data_subject_headline"] = any(
            k in title for k in ("Product", "Order", "Invoice", "Shipment")
        )
        checks["structured_data_filters"] = dialog.get_by_placeholder("Filter records...").is_visible()
        dialog.get_by_label("Rows per page").select_option("5")
        checks["structured_data_pagination"] = dialog.get_by_text("Showing 1-5 of").is_visible()
        first_cell = dialog.locator("tbody tr td").first.inner_text().strip()
        dialog.get_by_placeholder("Filter records...").fill(first_cell)
        checks["structured_data_filter_applies"] = (
            bool(first_cell) and dialog.locator("tbody tr").count() >= 1
            and dialog.locator("tbody tr td").first.inner_text().strip() == first_cell
        )
        dialog.get_by_role("button", name="Close").click()
        print("[OK] quick operations + structured data popup:", title, "sample cell:", first_cell)

        # 2. Governance Auto read reads the plain-English reply without any consent prompt.
        checks["no_read_aloud_consent_prompt"] = (
            page.get_by_text("May I read the response aloud?").count() == 0
        )
        spoken = page.evaluate("() => window.__voiceLog.utterances.join(' || ')")
        checks["auto_reads_reply_without_consent"] = "SPOKE:" in spoken and "Structured Results explorer" in spoken
        print("[OK] governance auto-read without consent prompt")

        # 3. Mute speaker: suppresses speech on the next reply.
        page.get_by_role("button", name="Mute Speaker").click()
        checks["mute_indicator"] = page.get_by_text("Speaker muted").is_visible()
        page.evaluate("() => window.__voiceLog.utterances = []")
        badges_before = _badge_count(page)
        page.get_by_role("button", name="Sales Invoices", exact=True).click()
        _wait_new_reply(page, badges_before)
        spoken = page.evaluate("() => window.__voiceLog.utterances.join(' || ')")
        checks["mute_suppresses_speech"] = spoken == ""
        checks["mute_suppresses_prompt"] = page.get_by_text("May I read the response aloud?").count() == 0
        while page.get_by_role("dialog").count():
            page.get_by_role("dialog").get_by_role("button", name="Close").click()
        page.get_by_role("button", name="Unmute Speaker").click()
        print("[OK] mute speaker")

        # 4. Structured attribute form popup submits "Done..." values back to assistant.
        chat_before = len(chat_bodies)
        badges_before = _badge_count(page)
        page.get_by_placeholder("Ask OFBiz assistant...").fill(SHIPMENT_CLARIFY_QUERY)
        page.get_by_role("button", name="Send").click()
        form = page.get_by_role("dialog", name="Clarify Shipment Area")
        form.wait_for(timeout=300_000)
        checks["attribute_form_popup"] = form.is_visible()
        form.get_by_label("Shipment Area").select_option("outbound/picking")
        form.get_by_label("Order ID (orderId)").fill("10024")
        form.get_by_role("button", name="Submit and say done").click()
        _wait_new_reply(page, badges_before, min_new=2)
        done_messages = [b.get("message", "") for b in chat_bodies[chat_before:]]
        checks["attribute_form_feeds_done_answer"] = any(
            "Done. Here are the requested values:" in m for m in done_messages
        )
        while page.get_by_role("dialog").count():
            page.get_by_role("dialog").get_by_role("button", name="Close").click()
        print("[OK] attribute form popup -> done answer")

        # 5. Speech-to-query uses the stubbed recognizer and sends the dictated message.
        chat_before = len(chat_bodies)
        badges_before = _badge_count(page)
        page.get_by_role("button", name="Speak Query").click()
        page.evaluate("() => window.__lastRecognition.emitFinal('list sales invoices')")
        _wait_new_reply(page, badges_before)
        dictated = [b.get("message", "") for b in chat_bodies[chat_before:]]
        checks["speech_to_query"] = any("list sales invoices" in m.lower() for m in dictated)
        while page.get_by_role("dialog").count():
            page.get_by_role("dialog").get_by_role("button", name="Close").click()
        print("[OK] speech to query")

        while page.get_by_role("dialog").count():
            page.get_by_role("dialog").get_by_role("button", name="Close").click()
        screenshot = OUT_DIR / "frontend_capabilities.png"
        page.screenshot(path=str(screenshot), full_page=True)
        browser.close()

    non_assistant = [c for c in api_calls if not c["url"].startswith(ASSISTANT_URL)]
    checks["assistant_only_browser_traffic"] = not non_assistant
    passed = all(checks.values())
    report = {
        "frontend_url": FRONTEND_URL,
        "assistant_url": ASSISTANT_URL,
        "checks": checks,
        "chat_messages": [b.get("message") for b in chat_bodies],
        "non_assistant_calls": non_assistant,
        "passed": passed,
        "screenshot": str(screenshot),
    }
    (OUT_DIR / "frontend_capabilities_result.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("\nFrontend capabilities:", sum(1 for v in checks.values() if v), "/", len(checks), "passed")
    for name, ok in checks.items():
        print(f"  [{'OK' if ok else 'FAIL'}] {name}")
    print("non-assistant browser calls=", len(non_assistant), "screenshot=", screenshot)
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
