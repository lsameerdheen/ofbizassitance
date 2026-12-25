"""Opt-in DeepEval evaluation for the live orders orchestrator.

Set ``RUN_AGENT_EVALS=1`` (and optionally ``DEEPEVAL_MAX_CASES``) to run.
The judge model is the local LiteLLM proxy already used by the agent, so no
external API key is required. Offline pytest runs skip this module.
"""
from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path

import pytest

ORDERS_DIR = Path(__file__).resolve().parents[1]
EVAL_DIR = ORDERS_DIR / "eval"
if str(EVAL_DIR) not in sys.path:
    sys.path.insert(0, str(EVAL_DIR))

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_AGENT_EVALS") != "1",
    reason="set RUN_AGENT_EVALS=1 to run live DeepEval cases",
)


def _judge():
    from deepeval.models import LiteLLMModel

    return LiteLLMModel(
        model=os.getenv("DEEPEVAL_MODEL", "openai/lms-gemma-4-12b"),
        base_url=os.getenv("DEEPEVAL_BASE_URL", "http://127.0.0.1:4000"),
        api_key=os.getenv("DEEPEVAL_API_KEY", "sk-1234567890"),
    )


def _load_cases():
    import orders_test

    cases = list(orders_test.CASES)
    limit = int(os.getenv("DEEPEVAL_MAX_CASES", str(len(cases))))
    return cases[:limit]


def _collect(cases):
    from agent import build_orchestrator, orchestrate_async
    from agent_builder import MemoryHandles

    async def _run():
        collected = []
        async with MemoryHandles() as handles:
            agent = build_orchestrator(
                redis_cp=handles.redis_cp,
                quatrant_store=handles.ltm_store,
            )
            for index, case in enumerate(cases):
                result = await orchestrate_async(
                    case.query,
                    agent=agent,
                    thread_id=f"pytest-eval-{index}-{case.name}",
                )
                reply = result.get("reply", result.get("user_message", result))
                text = reply if isinstance(reply, str) else json.dumps(reply, default=str)
                collected.append((case, text))
        return collected

    return asyncio.run(_run())


def test_orders_deepeval():
    from deepeval import assert_test
    from deepeval.metrics import TaskCompletionMetric
    from deepeval.test_case import LLMTestCase

    cases = _load_cases()
    assert cases, "no DeepEval cases configured"
    judge = _judge()
    failures = []

    for case, output in _collect(cases):
        test_case = LLMTestCase(input=case.query, actual_output=output)
        metric = TaskCompletionMetric(
            threshold=0.85,
            model=judge,
            async_mode=False,
            verbose_mode=True,
        )
        try:
            assert_test(test_case, metrics=[metric])
            print(f"[PASS] {case.name}")
        except AssertionError as exc:
            failures.append(f"{case.name}: {exc}")
            print(f"[FAIL] {case.name}: {exc}")
            print(f"[OUTPUT] {output[:600]}")

    assert not failures, "; ".join(failures)
