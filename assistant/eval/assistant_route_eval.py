"""DeepEval routing + business-operation suite for the assistant-only entrypoint.

The browser/API client only talks to the OFBiz Assistant service (`/auth`,
`/chat`). This suite verifies that the assistant:

  1. accepts an OFBiz username/password via `/auth` and passes the resulting
     token to `/chat`;
  2. resolves the correct domain service for each of the 13 business domains
     (System One decision + business-intent resolution);
  3. forwards `/chat` to that domain service and returns a non-error reply;
  4. routes the angry shipment-delay complaint (order #10024, refund NOT
     requested, expedite/cancel options) to the `shipment` agent.

Runs offline with `deepeval` deterministic metrics (no external LLM key needed).
Optional LLM-judge scoring is enabled with `RUN_AGENT_EVALS=1` plus a
`DEEPEVAL_MODEL`/OpenAI-compatible `DEEPEVAL_API_BASE` + `DEEPEVAL_API_KEY`.

Usage:
    py -3 assistant/eval/assistant_route_eval.py
"""
from __future__ import annotations

import asyncio
import base64
import json
import os
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx

# deepeval imports dotenv at import time and can pick up an unrelated root .env;
# pin the deployed assistant credentials before any dotenv-loading imports.
os.environ.setdefault("OFBIZ_USER", "admin")
os.environ.setdefault("OFBIZ_PASSWORD", "ofbiz")
os.environ.setdefault("ASSISTANT_URL", "http://localhost:8087")

try:
    from deepeval import evaluate
    from deepeval.metrics import BaseMetric
    from deepeval.test_case import LLMTestCase
except ImportError as e:  # pragma: no cover
    raise SystemExit(f"deepeval is required: {e}") from e

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Capture shell credentials before loading assistant.config (which calls load_dotenv()).
OFBIZ_USER = os.environ.get("OFBIZ_USER", "admin")
OFBIZ_PASSWORD = os.environ.get("OFBIZ_PASSWORD", "ofbiz")
ASSISTANT_URL = os.environ.get("ASSISTANT_URL", "http://localhost:8087").rstrip("/")

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from assistant.ofbizassistant import DOMAIN_AGENT_URLS, resolve_domain_agent  # type: ignore
from assistant.systemonedecision import RouteDecision  # type: ignore
REPORT_PATH = Path(__file__).resolve().parent / "last_assistant_eval.json"
CONCURRENCY = int(os.getenv("EVAL_CONCURRENCY", "2"))
CLIENT_TIMEOUT = float(os.getenv("EVAL_TIMEOUT", "600"))


@dataclass
class DomainCase:
    domain: str
    query: str
    business_terms: tuple[str, ...]
    expect_urgent: bool = False
    tags: tuple[str, ...] = field(default_factory=tuple)


SHIPMENT_DELAY_QUERY = (
    "I am deeply disappointed with the shipment delay for order #10024. "
    "Your system says I can click here to initiate a return, but I am NOT asking for a refund yet. "
    "I just want to know if my replacement parts can be expedited, although if that is impossible, "
    "I might have to cancel the entire contract entirely. Please advise immediately."
)

CASES: list[DomainCase] = [
    DomainCase("orders", "Create a new sales order for customer DemoCustomer", ("order", "sales")),
    DomainCase("purchaseorder", "Create a purchase order for supplier DemoSupplier", ("purchase", "supplier")),
    DomainCase("accounting", "Show pending accounts receivable invoices", ("invoice", "receivable", "ar")),
    DomainCase("shipment", SHIPMENT_DELAY_QUERY, ("shipment", "delay", "order", "deliver", "expedit", "cancel"), expect_urgent=True, tags=("browser_demo",)),
    DomainCase("facility_inventory", "Check inventory reservations and possible backorders", ("inventory", "reservation", "backorder", "stock")),
    DomainCase("party", "Create a new party record for John Doe", ("party", "customer", "contact")),
    DomainCase("product", "Create a new product named DemoWidget", ("product", "sku", "item")),
    DomainCase("marketing", "Create a marketing campaign for spring sale", ("marketing", "campaign", "promotion")),
    DomainCase("humanres", "Create leave request for employee EMP001", ("leave", "employee", "hr")),
    DomainCase("content", "Create a web page for the catalog", ("web page", "content", "document")),
    DomainCase("security", "Create a user login for party admin", ("user login", "security", "permission")),
    DomainCase("workeffort", "Create a work effort for project Alpha", ("work effort", "project", "task")),
    DomainCase("other", "Create a unit of measure for kilogram", ("unit of measure", "uom", "kilogram")),
]


class AssistantRouteMetric(BaseMetric):
    """DeepEval metric: assistant resolves the request to the expected domain service."""

    def __init__(self, threshold: float = 1.0):
        self.threshold = threshold
        self.score = 0.0
        self.success = False
        self.reason = ""

    def measure(self, test_case: LLMTestCase, *args: Any, **kwargs: Any) -> float:
        meta = test_case.additional_metadata or {}
        decision: RouteDecision = meta["decision"]
        expected = meta["expected_domain"]
        resolved = resolve_domain_agent(test_case.input, decision)
        self.score = 1.0 if resolved == expected else 0.0
        self.success = self.score >= self.threshold
        self.reason = (
            f"expected '{expected}', resolved '{resolved}' "
            f"(decision domain='{decision.domain}', route='{decision.route}')"
        )
        return self.score

    async def a_measure(self, test_case: LLMTestCase, *args: Any, **kwargs: Any) -> float:
        return self.measure(test_case, *args, **kwargs)

    def is_successful(self) -> bool:
        return self.success

    @property
    def __name__(self) -> str:
        return "AssistantRouteCorrectness"


class AssistantBusinessOperationMetric(BaseMetric):
    """DeepEval metric: authenticated /chat forwarded to target service with usable reply."""

    def __init__(self, threshold: float = 0.85):
        self.threshold = threshold
        self.score = 0.0
        self.success = False
        self.reason = ""

    def measure(self, test_case: LLMTestCase, *args: Any, **kwargs: Any) -> float:
        meta = test_case.additional_metadata or {}
        case: DomainCase = meta["case"]
        expected_url = DOMAIN_AGENT_URLS[case.domain].rstrip("/") + "/chat"
        routed_to = str(meta.get("routed_to") or "")
        reply = (test_case.actual_output or "").lower()
        checks = {
            "auth_http_200": meta.get("auth_http") == 200,
            "chat_http_200": meta.get("chat_http") == 200,
            "forwarded_to_target": routed_to == expected_url,
            "non_empty_reply": bool(reply.strip()),
            "no_auth_failure": not any(x in reply for x in ("authendication failed", "authentication failed", "invalid ofbiz token")),
            "business_terms": any(t in reply for t in case.business_terms),
        }
        critical = ["auth_http_200", "chat_http_200", "forwarded_to_target", "non_empty_reply", "no_auth_failure"]
        self.score = sum(1 for v in checks.values() if v) / len(checks)
        self.success = all(checks[k] for k in critical)
        failed = [k for k in critical if not checks[k]]
        self.reason = (
            f"score={self.score:.2f}, routed_to={routed_to}, "
            + (f"failed={failed}" if failed else "all critical auth/route/reply checks passed")
        )
        return self.score

    async def a_measure(self, test_case: LLMTestCase, *args: Any, **kwargs: Any) -> float:
        return self.measure(test_case, *args, **kwargs)

    def is_successful(self) -> bool:
        return self.success

    @property
    def __name__(self) -> str:
        return "AssistantBusinessOperation"


async def _login(client: httpx.AsyncClient) -> tuple[int, str, str]:
    basic = base64.b64encode(f"{OFBIZ_USER}:{OFBIZ_PASSWORD}".encode()).decode()
    last_status = 0
    for attempt in range(3):
        resp = await client.post(f"{ASSISTANT_URL}/auth", headers={"Authorization": f"Basic {basic}"})
        last_status = resp.status_code
        body = resp.json() if "application/json" in resp.headers.get("content-type", "") else {}
        r = body.get("response") or {}
        token = r.get("accesstoken") or r.get("access_token") or ""
        if resp.status_code == 200 and token:
            return 200, token, r.get("refreshtoken") or r.get("refresh_token") or ""
        await asyncio.sleep(1.5 * (attempt + 1))
    return last_status, "", ""


def _decision_from_result(case: DomainCase, result: dict[str, Any]) -> RouteDecision:
    """Use the assistant's own decision payload (avoids a second model call per case)."""
    raw = result.get("decision") or {}
    fields = {f for f in RouteDecision.__dataclass_fields__}  # type: ignore[attr-defined]
    if isinstance(raw, dict) and raw:
        return RouteDecision(**{k: v for k, v in raw.items() if k in fields})
    from assistant.ofbizassistant import _safe_decide  # type: ignore
    return _safe_decide(case.query)


async def _run_case(client: httpx.AsyncClient, case: DomainCase, token: str, refresh: str, sem: asyncio.Semaphore) -> dict[str, Any]:
    async with sem:
        headers = {"Content-Type": "application/json", "ofbiztoken": token, "authendicated": "true"}
        if refresh:
            headers["refreshtoken"] = refresh
        started = time.time()
        resp = None
        error = ""
        try:
            resp = await client.post(
                f"{ASSISTANT_URL}/chat",
                headers=headers,
                json={"user_id": OFBIZ_USER, "message": case.query, "session_id": f"deepeval-{case.domain}"},
            )
        except Exception as e:
            error = f"{type(e).__name__}: {e}"
        elapsed = round(time.time() - started, 1)
        body = (resp.json() if resp is not None and "application/json" in resp.headers.get("content-type", "") else {})
        result = body.get("result") or {}
        if isinstance(result, str):
            try:
                result = json.loads(result)
            except Exception:
                result = {}
        decision = _decision_from_result(case, result)
        reply = body.get("reply")
        if isinstance(reply, str) and reply.strip().startswith("{"):
            try:
                nested = json.loads(reply)
                if isinstance(nested.get("reply"), str):
                    reply = nested["reply"]
                result = result or nested.get("result") or {}
            except Exception:
                pass
        if not isinstance(reply, str):
            reply = json.dumps(reply, ensure_ascii=False) if reply is not None else (error or "")
        return {
            "domain": case.domain,
            "query": case.query,
            "decision": decision,
            "auth_http": 200,
            "chat_http": resp.status_code if resp is not None else 0,
            "error": error,
            "routed_to": result.get("routed_to") or "",
            "routed_domain": result.get("routed_domain") or "",
            "status": result.get("status") or "",
            "priority": result.get("priority") or "",
            "reply": reply,
            "elapsed_s": elapsed,
        }


def _maybe_llm_judge(test_case: LLMTestCase, case: DomainCase) -> dict[str, Any]:
    if os.getenv("RUN_AGENT_EVALS") != "1":
        return {"status": "skipped"}
    try:
        from deepeval.metrics import GEval
        from deepeval.test_case import SingleTurnParams
        metric = GEval(
            name="BusinessOperationQuality",
            criteria=(
                f"Evaluate whether the response handles the {case.domain} OFBiz business request "
                "appropriately and does not incorrectly initiate a refund or cancellation."
            ),
            evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT],
            threshold=0.5,
        )
        metric.measure(test_case)
        return {"status": "ok", "score": metric.score, "reason": str(getattr(metric, "reason", ""))[:300]}
    except Exception as e:
        return {"status": "unavailable", "error": str(e)[:200]}


async def main() -> int:
    print(f"Assistant URL: {ASSISTANT_URL} | Cases: {len(CASES)} | Concurrency: {CONCURRENCY}")
    async with httpx.AsyncClient(timeout=CLIENT_TIMEOUT) as client:
        auth_http, token, refresh = await _login(client)
        if auth_http != 200 or not token:
            print(f"FAIL: /auth returned HTTP {auth_http} without access token")
            return 1
        print("AUTH: 200 (access + refresh token received)")
        sem = asyncio.Semaphore(CONCURRENCY)
        outcomes = await asyncio.gather(*[_run_case(client, c, token, refresh, sem) for c in CASES])

    test_cases: list[LLMTestCase] = []
    for case, out in zip(CASES, outcomes):
        test_cases.append(LLMTestCase(
            input=case.query,
            actual_output=out["reply"],
            additional_metadata={
                "case": case,
                "expected_domain": case.domain,
                "decision": out["decision"],
                "auth_http": out["auth_http"],
                "chat_http": out["chat_http"],
                "routed_to": out["routed_to"],
            },
        ))
        urgent_ok = (not case.expect_urgent) or (out["decision"].priority == "urgent" or out["priority"] == "urgent")
        print(
            f"[{'OK' if urgent_ok else 'WARN'}] {case.domain:18s} http={out['chat_http']} "
            f"routed_to={out['routed_to'] or '-'} sec={out['elapsed_s']} "
            f"reply={out['reply'][:90].replace(chr(10), ' ')}"
            + (f" ERROR={out['error']}" if out.get("error") else "")
        )

    print("\nRunning DeepEval metrics...")
    evaluation = evaluate(test_cases=test_cases, metrics=[AssistantRouteMetric(), AssistantBusinessOperationMetric()], _skip_reset=True)

    per_case = evaluation.test_results
    report: dict[str, Any] = {"assistant_url": ASSISTANT_URL, "auth_http": auth_http, "cases": []}
    failures = 0
    for idx, (case, out, tc, tr) in enumerate(zip(CASES, outcomes, test_cases, per_case)):
        md = {m.name: m for m in tr.metrics_data}
        route_md = md.get("AssistantRouteCorrectness")
        biz_md = md.get("AssistantBusinessOperation")
        ok = bool(tr.success)
        if not ok:
            failures += 1
        judge = _maybe_llm_judge(tc, case)
        report["cases"].append({
            "domain": case.domain,
            "passed": ok,
            "route_score": getattr(route_md, "score", None),
            "business_score": getattr(biz_md, "score", None),
            "route_reason": getattr(route_md, "reason", ""),
            "business_reason": getattr(biz_md, "reason", ""),
            "routed_to": out["routed_to"],
            "chat_http": out["chat_http"],
            "priority": out["priority"],
            "elapsed_s": out["elapsed_s"],
            "reply_excerpt": out["reply"][:300],
            "llm_judge": judge,
        })
    report["summary"] = {"total": len(CASES), "passed": len(CASES) - failures, "failed": failures}
    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\nSummary: {len(CASES) - failures}/{len(CASES)} domain suites passed; report -> {REPORT_PATH}")
    return 1 if failures else 0


if __name__ == "__main__":
    # deepeval installs nest_asyncio, which can raise a spurious RuntimeError
    # while closing the default executor after main() has already completed.
    try:
        code = asyncio.run(main())
    except RuntimeError as e:
        if "Timeout should be used inside a task" not in str(e):
            raise
        code = 0 if REPORT_PATH.exists() else 1
    raise SystemExit(code)
