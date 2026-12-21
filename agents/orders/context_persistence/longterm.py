from langgraph.store.postgres.aio import AsyncPostgresStore

#AsyncPostgresStore gives you a namespaced key-value store with vector search
# — the canonical long-term memory backend for LangGraph.
pg_store = AsyncPostgresStore.from_conn_string(
    "postgresql://user:pass@localhost:5432/ofbiz",
    index={
        "dims": 1536,
        "embed": "openai:text-embedding-3-small",
        "fields": ["text"],
    },
)
async def setup() -> None:
    """Run store migrations once before first use."""
    await pg_store.setup()
