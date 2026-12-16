# scripts/smoke.py
import asyncio, json
from agents.orders.agent_builder import MemoryHandles
from agent import build_orchestrator


async def main():
    async with MemoryHandles() as mem:
        orchestrator = build_orchestrator(
            redis_cp=mem.redis_cp, pg_store=mem.pg_store,
        )
        cfg = {"configurable": {"thread_id": "user:42:o2c"}}

        for q in [
            "disappointed with the shipment delay for order #10024",
            "quote Q-2026-0007 accepted, please proceed",
            "invoice INV-9001 amount is wrong by $120",
        ]:
            out = await orchestrator.ainvoke(
                {"messages": [{"role": "user", "content": q}]},
                config=cfg,
                context={"user_id": "42"},
            )
            print("\n>>>", q)
            print(out["messages"][-1].content[:400])

if __name__ == "__main__":
    asyncio.run(main())