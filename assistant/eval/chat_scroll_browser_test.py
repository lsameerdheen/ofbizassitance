"""Browser check that the chat viewport stays fixed and only messages scroll.

Uses the UI's Interactive Mock Mode so no live OFBiz traffic is required.

Usage:
    py -3 assistant/eval/chat_scroll_browser_test.py
    FRONTEND_URL=https://<route> py -3 assistant/eval/chat_scroll_browser_test.py
"""
from __future__ import annotations

import os
import sys
from typing import Any

from playwright.sync_api import sync_playwright

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173").rstrip("/")
MESSAGE_COUNT = 12
PROMPTS = [
    "show pending AR invoices",
    "check shipment delays",
    "list product catalog",
    "show open sales orders",
    "what is the inventory status",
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


def _assert_scroll_layout(page: Any, label: str, *, tolerate_page_scroll: bool = False) -> None:
    metrics = page.evaluate(
        """() => {
          const main = document.querySelector('#ofbiz-chat-main');
          const scroller = main?.querySelector('.ofbiz-chat-scroll');
          const form = main?.querySelector('form');
          const header = main?.firstElementChild;
          const r = (el) => el ? el.getBoundingClientRect().toJSON() : null;
          return {
            viewportHeight: window.innerHeight,
            docScrollHeight: document.documentElement.scrollHeight,
            scrollerScrollHeight: scroller?.scrollHeight ?? 0,
            scrollerClientHeight: scroller?.clientHeight ?? 0,
            scrollerOverflowY: scroller ? getComputedStyle(scroller).overflowY : '',
            mainRect: r(main),
            headerRect: r(header),
            formRect: r(form),
            bubbleCount: document.querySelectorAll('div.whitespace-pre-wrap.text-sm').length,
          };
        }"""
    )
    assert metrics["bubbleCount"] >= MESSAGE_COUNT, f"{label}: expected {MESSAGE_COUNT} bubbles, got {metrics['bubbleCount']}"
    assert metrics["scrollerOverflowY"] == "auto", f"{label}: scroller overflowY={metrics['scrollerOverflowY']}"
    assert metrics["scrollerScrollHeight"] > metrics["scrollerClientHeight"], (
        f"{label}: expected overflowing message list, got scroll={metrics['scrollerScrollHeight']} client={metrics['scrollerClientHeight']}"
    )
    assert metrics["formRect"] and metrics["formRect"]["bottom"] <= metrics["mainRect"]["bottom"] + 2, (
        f"{label}: composer escaped chat container: {metrics['formRect']} vs {metrics['mainRect']}"
    )
    assert metrics["headerRect"] and metrics["headerRect"]["top"] >= -2, (
        f"{label}: chat header scrolled out of view: {metrics['headerRect']}"
    )
    if not tolerate_page_scroll:
        assert metrics["docScrollHeight"] <= metrics["viewportHeight"] + 2, (
            f"{label}: page expanded beyond viewport ({metrics['docScrollHeight']} > {metrics['viewportHeight']})"
        )
    assert metrics["formRect"]["bottom"] <= metrics["viewportHeight"] + 2, (
        f"{label}: composer below viewport: {metrics['formRect']['bottom']} > {metrics['viewportHeight']}"
    )

    # Scrolling to the bottom keeps the newest reply reachable.
    page.evaluate(
        """() => {
          const s = document.querySelector('#ofbiz-chat-main .ofbiz-chat-scroll');
          s.scrollTop = s.scrollHeight;
        }"""
    )
    at_bottom = page.evaluate(
        """() => {
          const s = document.querySelector('#ofbiz-chat-main .ofbiz-chat-scroll');
          return s.scrollTop + s.clientHeight >= s.scrollHeight - 4;
        }"""
    )
    assert at_bottom, f"{label}: message list did not scroll to bottom"
    print(
        f"[OK] {label}: bubbles={metrics['bubbleCount']} "
        f"message_scroll={metrics['scrollerScrollHeight']}>{metrics['scrollerClientHeight']} "
        f"doc={metrics['docScrollHeight']}/{metrics['viewportHeight']} "
        f"composer_bottom={metrics['formRect']['bottom']:.0f}"
    )


def main() -> int:
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, executable_path=_chrome_path(), args=["--no-sandbox"])
        context = browser.new_context(viewport={"width": 1500, "height": 900})
        page = context.new_page()
        page.goto(FRONTEND_URL, wait_until="domcontentloaded", timeout=60_000)
        page.wait_for_selector("text=OFBiz AI Agent Portal", timeout=30_000)

        page.get_by_role("button", name="API Config").click()
        page.get_by_label("Use Interactive Mock Mode").check()
        page.get_by_role("button", name="Done").click()
        page.get_by_placeholder("e.g., admin").fill("admin")
        page.get_by_placeholder("Enter OFBiz password").fill("ofbiz")
        page.get_by_role("button", name="Start Authendicated Session").click()
        page.wait_for_selector("text=OFBiz Assistant Portal", timeout=30_000)

        composer = page.get_by_placeholder("Ask OFBiz assistant...")
        send = page.get_by_role("button", name="Send")
        for i in range(MESSAGE_COUNT):
            composer.fill(f"{PROMPTS[i % len(PROMPTS)]} #{i + 1}")
            send.click()
            page.wait_for_function(
                "(n) => document.querySelectorAll('div.whitespace-pre-wrap.text-sm').length >= n",
                arg=(i + 1) * 2,
                timeout=20_000,
            )
            # Let the mock reply settle before sending the next turn.
            page.wait_for_function(
                "() => !Array.from(document.querySelectorAll('button')).some(b => b.textContent.includes('Consulting OFBiz Assistant'))",
                timeout=20_000,
            )

        _assert_scroll_layout(page, "desktop 1500x900")

        page.set_viewport_size({"width": 390, "height": 844})
        page.wait_for_timeout(300)
        page.evaluate(
            """() => {
              window.scrollTo(0, document.documentElement.scrollHeight);
              document.querySelectorAll('.ofbiz-chat-scroll').forEach(s => { s.scrollTop = s.scrollHeight; });
            }"""
        )
        page.wait_for_timeout(200)
        _assert_scroll_layout(page, "mobile 390x844", tolerate_page_scroll=True)
        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
