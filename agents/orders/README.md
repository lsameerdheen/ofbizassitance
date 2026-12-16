User request
   │
   ▼
┌─────────────────────────────────────────────┐
│  Orchestrator Agent  (create_deep_agent)     │
│  • system_prompt  = O2C routing rules        │
│  • memory        = ./memory.md (AGENTS.md)   │
│  • skills        = ./skills/ofbiz-order-o2c/ │
│  • subagents     = quote / fulfil / finance  │
│  • checkpointer  = RedisSaver  (short-term)  │
│  • store         = PostgresStore (long-term) │
└──────────────┬──────────────────────────────┘
               │
      ┌────────┼────────┐
      ▼        ▼        ▼
   Skills   Memory   Tools
   (SKILL.md) (AGENTS.md) (OFBiz services)

Deep Agents gives you a filesystem, task planner, subagent delegation, summarisation and skills out of the box; you opt into memory, skills and persistence via constructor parameters.

2. Folder Layout
text
o2c-agent/
├── agent.py                      ← orchestrator factory
├── config.py                     ← env + connection URIs
├── memory.md                     ← project memory (AGENTS.md format)
├── skills/
│   └── ofbiz-order-o2c/  
│       ├── SKILL.md              ← REQUIRED entry point (frontmatter + router)
│       └── references/
│           ├── 00-overview.md
│           ├── 01-terms.md
│           ├── 02-guard-rails.md
│           ├── 03-formulas.md
│           ├── 04-table-map.md
│           ├── 05.1-quote-create.md
│           ├── 05.2-quote-convert.md
│           ├── 06.1-order-create.md
│           ├── … (all clause files)
│           └── 09.2-order-archive.md
├── subagents/
│   ├── quote_agent.py
│   ├── fulfilment_agent.py
│   └── finance_agent.py
├── tools/
│   └── ofbiz_tools.py            ← createOrder, changeOrderStatus, …
└── eval/
│   └── orders_test.py            ← opt-in live DeepEval runner
Why this works with Deep Agents: skills=["./skills/"] tells the framework to scan every subdirectory for a SKILL.md; frontmatter is loaded at startup and the body is read only when the prompt matches (progressive disclosure).

Configuration Matrix:
Concern	Choice	Why
Skill discovery	skills=["./skills/"] + SKILL.md per folder	Deep Agents reads frontmatter at startup, body on demand
Always-on context	memory=["./memory.md"]	Re-injected every session; no prompt rebuild
Short-term	AsyncRedisSaver	Thread-scoped, TTL-controlled, sub-ms latency
Long-term	AsyncPostgresStore + pgvector	Namespaced KV + semantic search
Memory extraction	LangMem (optional)	LLM decides what to persist; zero custom schema code
Delegation	subagents=[…]	Keeps orchestrator context lean
Human-in-the-loop	interrupt_on={"approve_order": True}	Requires checkpointer (Redis provides it)
Evaluation	DeepEval TaskCompletionMetric + ToolCorrectnessMetric	Trajectory-aware; opt-in live runner in `eval/` (`RUN_AGENT_EVALS=1`)

Quick-Start Checklist:
pip install deepagents langgraph langgraph-checkpoint-redis langgraph-checkpoint-postgres deepeval langmem

Move memory.md to project root; keep SKILL.md at skills/ofbiz-order-o2c/SKILL.md.

Start Redis (docker run -p 6379:6379 redis) and Postgres with pgvector.

Run await redis_checkpointer.asetup() and await pg_store.setup() once.

Build the agent with build_agent(...) and invoke per user turn using thread_id = user:<id>:o2c.

Run the offline agent suite from the repository root: `py -3 skills/testing/ofbiz-agents/tests/run.py` (stdlib unittest, no services). The live DeepEval runner in `eval/orders_test.py` needs a real Redis/Qdrant/LLM/OFBiz stack and exits unless `RUN_AGENT_EVALS=1`; fail it if ToolCorrectnessMetric < 0.9 or TaskCompletionMetric < 0.85.

This gives you an orchestrator that routes by skill, remembers per thread in Redis, remembers per user across threads in Postgres, and is guarded by trajectory-level DeepEval assertions — all using the native Deep Agents primitives rather than custom glue.


docker structure

o2c-agent/
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .env.example
├── requirements.txt
├── entrypoint.sh
├── config.py                   ← updated to read from env
├── agent.py
├── memory.md
├── skills/…                    ← as before
├── subagents/…
├── tools/…
├── tests/…
└── db/
    └── init/
        └── 01-init.sql          ← Postgres bootstrapUpdated imports and structure in server.py
