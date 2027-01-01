"""Browser login + demo-data business-operation validation through the assistant.

Acts as an OFBiz architect logged into the OFBiz agent front end as
`admin`/`ofbiz`, submits the four supplied demo-data business prompts to chat,
and validates each reply against independent OFBiz REST API queries (or an
optional LLM judge when `RUN_AGENT_EVALS=1` with a configured DeepEval model).

Browser traffic is asserted assistant-only (`/auth`, `/refresh`, `/chat` on
`ASSISTANT_URL`); the assistant forwards internally to the resolved domain
agent, which executes the business operation against OFBiz.

Usage:
    py -3 assistant/eval/demo_bizops_browser_test.py
"""
from __future__ import annotations

import base64
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Any

import httpx
from playwright.sync_api import sync_playwright

os.environ.setdefault("OFBIZ_USER", "admin")
os.environ.setdefault("OFBIZ_PASSWORD", "ofbiz")
os.environ.setdefault("ASSISTANT_URL", "http://localhost:8087")
os.environ.setdefault("OFBIZ_BASE_URL", "http://localhost:8080")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173").rstrip("/")
ASSISTANT_URL = os.getenv("ASSISTANT_URL", "http://localhost:8087").rstrip("/")
OFBIZ_BASE_URL = os.getenv("OFBIZ_BASE_URL", "http://localhost:8080").rstrip("/")
OFBIZ_USER = os.environ["OFBIZ_USER"]
OFBIZ_PASSWORD = os.environ["OFBIZ_PASSWORD"]
OUT_DIR = Path(__file__).resolve().parent

EXAMPLE_1 = (
    "You are an AI assistant integrated with the Apache OFBiz demo project (e.g., the ordermgr or ecommerce module). "
    "Your task is to analyze a customer’s order, check the status and estimated delivery date of its associated shipment, "
    "and determine whether the order should be cancelled because the shipment is expected to arrive after the confirmed "
    "delivery date. where for the response or query from chat reply with order id DEMO10090 whcih is demo sales order id"
)
EXAMPLE_2 = (
    "I am deeply disappointed with the shipment delay for order DEMO10090. Your system says I can click here to "
    "initiate a return, but I am NOT asking for a refund yet. I just want to know if my replacement parts can be "
    "expedited, although if that is impossible, I might have to cancel the entire contract entirely. Please advise immediately."
)
EXAMPLE_3 = "list the product catalog for create order"
EXAMPLE_4 = "create a sales order and list back the orders"

CASES = [
    {"name": "example_1_order_shipment_decision", "query": EXAMPLE_1, "domain": "shipment", "wait_for": "DEMO10090"},
    {"name": "example_2_angry_shipment_delay", "query": EXAMPLE_2, "domain": "shipment", "wait_for": "No return or refund"},
    {"name": "example_3_product_catalog", "query": EXAMPLE_3, "domain": "product", "wait_for": "Structured Results explorer"},
    {"name": "example_4_create_sales_order", "query": EXAMPLE_4, "domain": "orders", "wait_for": "Structured Results explorer"},
]


class OfbizOracle:
    """Independent OFBiz REST client used to validate chat replies."""

    def __init__(self) -> None:
        self.client = httpx.Client(base_url=OFBIZ_BASE_URL, timeout=90.0, verify=False)
        basic = base64.b64encode(f"{OFBIZ_USER}:{OFBIZ_PASSWORD}".encode()).decode()
        r = self.client.post("/rest/auth/api/token", headers={"Authorization": "Basic " + basic, "Accept": "application/json"})
        r.raise_for_status()
        self.token = (r.json().get("data") or {}).get("access_token")
        if not self.token:
            raise RuntimeError("OFBiz oracle token login failed")

    def execute(self, service: str, payload: dict[str, Any]) -> dict[str, Any]:
        r = self.client.post(
            "/rest/api/execute",
            json={"serviceName": service, "payload": payload},
            headers={"Authorization": "Bearer " + self.token, "Accept": "application/json"},
        )
        r.raise_for_status()
        body = r.json()
        if body.get("statusCode", 200) >= 400:
            raise RuntimeError(body.get("errorDescription") or body.get("errorMessage") or service)
        data = body.get("data") or {}
        return data.get("result") or data

    def find(self, entity: str, fields: dict[str, Any] | None = None, size: int = 20) -> list[dict[str, Any]]:
        fields = fields or {}
        res = self.execute("performFindList", {
            "entityName": entity, "inputFields": fields,
            "noConditionFind": "Y" if not fields else "N", "viewSize": str(size),
        })
        return res.get("list") or []


def _shipment_checks(oracle: OfbizOracle, reply: str, result: dict[str, Any], angry: bool) -> tuple[dict[str, bool], dict[str, Any]]:
    order_id = "DEMO10090"
    order_status = oracle.execute("getOrderStatus", {"orderId": order_id}).get("statusId")
    shipments = oracle.find("Shipment", {"primaryOrderId": order_id})
    shipment = shipments[0] if shipments else {}
    items = oracle.find("OrderItem", {"orderId": order_id})
    schedule = oracle.find("OrderDeliverySchedule", {"orderId": order_id})
    eta = shipment.get("estimatedArrivalDate") or shipment.get("estimatedDeliveryDate")
    confirmed = (schedule[0].get("estimatedDeliveryDate") or schedule[0].get("deliveryDate")) if schedule else None

    checks = {
        "order_status_matches_api": bool(order_status and order_status in reply and result.get("orderStatus") == order_status),
        "shipment_id_matches_api": bool(shipment.get("shipmentId") and shipment["shipmentId"] in reply and (result.get("shipment") or {}).get("shipmentId") == shipment["shipmentId"]),
        "shipment_status_matches_api": bool(shipment.get("statusId") and shipment["statusId"] in reply),
        "order_item_matches_api": bool(items and all(i.get("productId", "") in reply for i in items[:2])),
        "eta_grounded": (
            (bool(eta and confirmed) and ("ETA" in reply or "estimated delivery" in reply.lower()))
            or (not (eta and confirmed) and ("not populated" in reply.lower() or "not recorded" in reply.lower())
                and "ETA is later than the confirmed delivery date" not in reply)
        ),
        "cancellation_decision_consistent": (
            (bool(eta and confirmed and str(eta) > str(confirmed)) and "recommend cancellation" in reply.lower())
            or (not (eta and confirmed and str(eta) > str(confirmed)) and "not automatically recommended" in reply.lower())
        ),
    }
    if angry:
        ops = result.get("ofbiz_operations") or []
        checks.update({
            "urgent_priority": result.get("priority") == "urgent",
            "no_return_or_refund_initiated": "no return or refund has been initiated" in reply.lower()
                and not any("return" in str(op.get("service", "")).lower() or "refund" in str(op.get("service", "")).lower() for op in ops),
            "expedite_option_present": "expedite" in reply.lower(),
            "cancel_option_present": "cancel" in reply.lower(),
        })
    evidence = {
        "orderId": order_id, "orderStatus": order_status,
        "shipmentId": shipment.get("shipmentId"), "shipmentStatus": shipment.get("statusId"),
        "estimatedArrivalDate": eta, "confirmedDeliveryDate": confirmed,
        "orderItems": [{"productId": i.get("productId"), "quantity": i.get("quantity")} for i in items],
    }
    return checks, evidence


def _catalog_checks(oracle: OfbizOracle, reply: str, result: dict[str, Any], dataset: dict[str, Any] | None) -> tuple[dict[str, bool], dict[str, Any]]:
    catalogs = oracle.find("ProdCatalog", {"prodCatalogId": "DemoCatalog"})
    browse = oracle.find("ProdCatalogCategory", {"prodCatalogId": "DemoCatalog", "prodCatalogCategoryTypeId": "PCCT_BROWSE_ROOT"})
    members = oracle.find("ProductCategoryMember", {"productCategoryId": "100"}, size=15)
    product_ids = [m.get("productId") for m in members if m.get("productId")]
    prices = oracle.find("ProductPrice", {"productId": "GZ-1000", "productPriceTypeId": "DEFAULT_PRICE", "currencyUomId": "USD"})
    expected_price = prices[0].get("price") if prices else None
    # Structured records are validated from the Data Explorer payload, not from chat.
    record_text = json.dumps({"structured_data": dataset, "result": result}, default=str)
    checks = {
        "catalog_matches_api": bool(catalogs and "DemoCatalog" in record_text and (result.get("catalog") or {}).get("prodCatalogId") == "DemoCatalog"),
        "browse_root_matches_api": bool(browse and all(b.get("productCategoryId", "") in record_text for b in browse[:2])),
        "products_from_category_api": sum(1 for pid in product_ids[:6] if pid and pid in record_text) >= 3,
        "price_matches_api": bool(expected_price is not None and (f"USD {expected_price}" in record_text or str(expected_price) in record_text)),
        "no_structured_records_in_chat": "=" not in reply and "records (" not in reply and "DemoCatalog" not in reply,
    }
    return checks, {"prodCatalogId": "DemoCatalog", "browseRoots": [b.get("productCategoryId") for b in browse], "sampleProducts": product_ids[:6], "defaultPriceUSD": expected_price}


def _create_order_checks(oracle: OfbizOracle, reply: str, result: dict[str, Any], dataset: dict[str, Any] | None = None) -> tuple[dict[str, bool], dict[str, Any]]:
    new_id = result.get("createdOrderId")
    orders = oracle.execute("findOrders", {"orderTypeId": "SALES_ORDER", "viewSize": "10"}).get("orderList") or []
    order_ids = {o.get("orderId") for o in orders}
    created_items = oracle.find("OrderItem", {"orderId": new_id}) if new_id else []
    listed = result.get("salesOrders") or []
    record_text = json.dumps({"structured_data": dataset, "result": result}, default=str)
    checks = {
        "created_order_exists_in_ofbiz": bool(new_id and new_id in order_ids and new_id in record_text),
        "created_order_item_matches_api": bool(created_items and created_items[0].get("productId", "") in record_text
                                               and str(created_items[0].get("unitPrice")) in record_text),
        "listed_orders_match_api": len(listed) >= 2 and all(o.get("orderId") in order_ids for o in listed),
        "order_status_matches_api": bool(new_id and (result.get("createdOrderItems") or [{}])[0].get("statusId")
                                        == (created_items[0].get("statusId") if created_items else None)),
        "no_structured_records_in_chat": "=" not in reply and "records (" not in reply,
    }
    return checks, {"createdOrderId": new_id, "salesOrderIds": sorted(order_ids), "createdItems": created_items}


def validate_reply(oracle: OfbizOracle, case: dict[str, Any], reply: str, result: dict[str, Any], route_text: str, dataset: dict[str, Any] | None = None) -> dict[str, Any]:
    name = case["name"]
    if "example_1" in name or "example_2" in name:
        checks, evidence = _shipment_checks(oracle, reply, result, angry=("example_2" in name))
    elif "example_3" in name:
        checks, evidence = _catalog_checks(oracle, reply, result, dataset)
    elif "example_4" in name:
        checks, evidence = _create_order_checks(oracle, reply, result, dataset)
    else:
        checks, evidence = {}, {}
    checks["routed_via_assistant"] = "Routed via Assistant" in route_text
    checks["expected_domain_service"] = case["domain"] in route_text.lower()
    checks["non_empty_grounded_reply"] = bool(reply.strip()) and not reply.strip().startswith("{")

    judge = None
    if os.getenv("RUN_AGENT_EVALS") == "1":
        judge = _llm_judge(case["query"], reply, json.dumps(evidence, default=str)[:1500])
        if judge is not None:
            checks["llm_judge_relevant_and_grounded"] = judge.get("score", 0) >= 0.7

    score = round(sum(1 for v in checks.values() if v) / max(1, len(checks)), 3)
    return {
        "case": name, "passed": all(checks.values()), "score": score,
        "checks": checks, "evidence": evidence, "llm_judge": judge,
        "route_badge": route_text, "reply": reply,
    }


def _llm_judge(query: str, reply: str, evidence: str) -> dict[str, Any] | None:
    """Optional DeepEval LLM-as-judge (enabled only when RUN_AGENT_EVALS=1)."""
    try:
        from deepeval.metrics import GEval
        from deepeval.test_case import LLMTestCase, LLMTestCaseParams
        metric = GEval(
            name="OFBizBusinessOperationGroundedness",
            criteria="The actual output answers the user's OFBiz business operation accurately and is grounded in the provided OFBiz API evidence without inventing IDs, prices, or dates.",
            evaluation_params=[LLMTestCaseParams.INPUT, LLMTestCaseParams.ACTUAL_OUTPUT, LLMTestCaseParams.CONTEXT],
            threshold=0.7,
        )
        tc = LLMTestCase(input=query, actual_output=reply, context=[evidence])
        metric.measure(tc)
        return {"score": metric.score, "reason": metric.reason, "success": metric.is_successful()}
    except Exception as exc:
        return {"score": None, "error": str(exc)[:300]}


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
    oracle = OfbizOracle()
    api_calls: list[dict[str, Any]] = []
    chat_responses: list[dict[str, Any]] = []
    tokens: dict[str, str] = {}
    results: list[dict[str, Any]] = []

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, executable_path=_chrome_path(), args=["--no-sandbox"])
        context = browser.new_context(viewport={"width": 1500, "height": 1000})
        page = context.new_page()

        def record_request(req: Any) -> None:
            if any(p in req.url for p in ("/auth", "/chat", "/refresh")):
                api_calls.append({"method": req.method, "url": req.url})

        def capture_auth(resp: Any) -> None:
            if "/auth" in resp.url and resp.status == 200:
                try:
                    body = resp.json()
                    tok = (body.get("response") or {}).get("accesstoken")
                    if tok:
                        tokens["access_token"] = tok
                except Exception:
                    pass
            if "/chat" in resp.url and resp.status == 200:
                try:
                    chat_responses.append(resp.json())
                except Exception:
                    chat_responses.append({})

        page.on("request", record_request)
        page.on("response", capture_auth)
        page.goto(FRONTEND_URL, wait_until="domcontentloaded", timeout=60_000)
        page.wait_for_selector("text=OFBiz AI Agent Portal", timeout=30_000)
        page.get_by_placeholder("e.g., admin").fill(OFBIZ_USER)
        page.get_by_placeholder("Enter OFBiz password").fill(OFBIZ_PASSWORD)
        page.get_by_role("button", name="Start Authendicated Session").click()
        page.wait_for_selector("text=OFBiz Assistant Portal", timeout=60_000)
        assert any(c["url"].startswith(ASSISTANT_URL + "/auth") for c in api_calls), "frontend did not call assistant /auth"
        print("LOGIN: admin/ofbiz authenticated through OFBiz agent frontend")

        for case in CASES:
            # Structured-data / attribute-form popups are modal; close them before the
            # next business prompt so the composer stays reachable.
            while page.get_by_role("dialog").count():
                page.get_by_role("dialog").get_by_role("button", name="Close").click()
            started = time.time()
            chat_before = len(chat_responses)
            badges_before = page.locator("text=Routed via Assistant").count()
            page.get_by_placeholder("Ask OFBiz assistant...").fill(case["query"])
            page.get_by_role("button", name="Send").click()
            # Wait for both the new route badge and the grounded business reply.
            marker = case["wait_for"]
            page.wait_for_function(
                """([n, marker]) => {
                    const badges = Array.from(document.querySelectorAll('div'))
                        .filter(d => d.children.length === 0 && d.textContent.includes('Routed via Assistant'));
                    const replies = Array.from(document.querySelectorAll('div.whitespace-pre-wrap.text-sm'));
                    return badges.length > n && replies.some(r => r.textContent.includes(marker));
                }""",
                arg=[badges_before, marker],
                timeout=300_000,
            )
            route_text = page.locator("text=Routed via Assistant").last.inner_text()
            reply = page.locator("div.whitespace-pre-wrap.text-sm").last.inner_text()
            # Recover structured result directly from the browser's assistant /chat
            # response. The assistant envelope carries routing/priority fields while
            # the nested `result` holds the domain business-operation payload.
            chat_body = chat_responses[chat_before] if len(chat_responses) > chat_before else {}
            envelope = chat_body.get("result") or {}
            bizop = envelope.get("result") if isinstance(envelope.get("result"), dict) else {}
            if not bizop and isinstance(envelope.get("reply"), str) and envelope["reply"].startswith("{"):
                try:
                    bizop = json.loads(envelope["reply"]).get("result") or {}
                except Exception:
                    bizop = {}
            chat_result = {**bizop, **envelope, "priority": envelope.get("priority") or bizop.get("priority")}

            validated = validate_reply(oracle, case, reply, chat_result, route_text, chat_body.get("structured_data"))
            validated["elapsed_sec"] = round(time.time() - started, 1)
            results.append(validated)
            print(f"[{'OK' if validated['passed'] else 'FAIL'}] {case['name']} ({validated['elapsed_sec']}s, score={validated['score']})")
            print(f"      route: {route_text}")
            print(f"      checks: {validated['checks']}")
            print(f"      reply: {reply[:220].replace(chr(10), ' ')}")

        screenshot = OUT_DIR / "demo_bizops_browser.png"
        page.screenshot(path=str(screenshot), full_page=True)
        browser.close()

    non_assistant = [c for c in api_calls if not c["url"].startswith(ASSISTANT_URL)]
    passed = all(r["passed"] for r in results) and not non_assistant
    report = {
        "frontend_url": FRONTEND_URL,
        "assistant_url": ASSISTANT_URL,
        "ofbiz_url": OFBIZ_BASE_URL,
        "login": {"user": OFBIZ_USER, "via": "frontend", "token_received": bool(tokens.get("access_token"))},
        "api_calls": api_calls,
        "non_assistant_calls": non_assistant,
        "results": results,
        "passed": passed,
    }
    (OUT_DIR / "demo_bizops_browser_result.json").write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
    print(f"\nDemo-data browser suite: {sum(1 for r in results if r['passed'])}/{len(results)} passed; "
          f"non-assistant browser calls={len(non_assistant)}; screenshot={screenshot}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
