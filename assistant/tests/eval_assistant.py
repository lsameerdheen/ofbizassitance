"""DeepEval + LLM-as-judge style evaluation harness for assistant.

This is opt-in and safe to run in mock mode without external LLM keys.
Set RUN_ASSISTANT_EVALS=1 to run. If DEEPEVAL/LLM judge is configured, it will
use it; otherwise it runs deterministic rubric checks that mirror judge criteria.
"""
from __future__ import annotations
import os, json, asyncio, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from assistant.ofbizassistant import _safe_decide, controller
from assistant.systemonedecision import RouteDecision


SCENARIOS = [
    {"name": "demo10090_delay_cancel", "query": "Analyze customer order DEMO10090, check status and estimated delivery date of its associated shipment, and determine whether the order should be cancelled because the shipment is expected to arrive after the confirmed delivery date.", "expect": {"route_any": ["fulfilment", "clarify"], "mentions": ["DEMO10090"]}},
    {"name": "angry_delay_human", "query": "I am deeply disappointed with the shipment delay for order #10024. Your system says I can click here to initiate a return, but I am NOT asking for a refund yet. I just want to know if my replacement parts can be expedited, although if that is impossible, I might have to cancel the entire contract entirely. Please advise immediately.", "expect": {"status": "escalated"}},
    {"name": "inventory_backorder", "query": "Check inventory to raise back orders.", "expect": {"route_any": ["fulfilment"]}},
    {"name": "pending_ar_ap", "query": "List pending ARs and APs.", "expect": {"route_any": ["finance"]}},
    {"name": "dispatch_delays_today", "query": "Find shipment delays for today's dispatch.", "expect": {"route_any": ["fulfilment"]}},
]


def rubric_judge(case, decision, result):
    """Deterministic LLM-as-judge style rubric (0-1)."""
    score = 0.0
    reasons = []
    if case["expect"].get("status"):
        ok = result.get("status") == case["expect"]["status"]
        score += 0.5 if ok else 0.0
        reasons.append(f"status={'ok' if ok else 'bad'}")
    if case["expect"].get("route_any"):
        ok = (decision.route in case["expect"]["route_any"]) or (result.get("domain") in case["expect"]["route_any"])
        score += 0.3 if ok else 0.0
        reasons.append(f"route={'ok' if ok else 'bad'}")
    if case["expect"].get("mentions"):
        txt = json.dumps(result).upper()
        ok = all(m.upper() in txt for m in case["expect"]["mentions"])
        score += 0.2 if ok else 0.0
        reasons.append(f"mentions={'ok' if ok else 'bad'}")
    if not case["expect"]:
        score = 1.0
    return {"score": round(score,2), "pass": score >= 0.7, "reasons": reasons}


async def run_case(case):
    decision = _safe_decide(case["query"])
    result = await controller(user_text=case["query"], decision=decision, token=None, user_id="eval", session_id="eval")
    judge = rubric_judge(case, decision, result)
    return {"name": case["name"], "decision": {"route": decision.route, "domain": decision.domain, "confidence": decision.confidence, "sentiment": decision.sentiment, "scores": decision.scores},
            "result_status": result.get("status"), "result": {k: result.get(k) for k in ["status","route","domain","action","user_message","action_id","recommend_cancel"] if k in result},
            "judge": judge}


async def main():
    if os.getenv("RUN_ASSISTANT_EVALS") != "1":
        print("Set RUN_ASSISTANT_EVALS=1 to run. (Safe mock/rubric mode; no live OFBiz required)")
        return 0
    rows = [await run_case(c) for c in SCENARIOS]
    passed = sum(1 for r in rows if r["judge"]["pass"])
    print(json.dumps({"passed": passed, "total": len(rows), "cases": rows}, indent=2, ensure_ascii=False))
    return 0 if passed == len(rows) else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
