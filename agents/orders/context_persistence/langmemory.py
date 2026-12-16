from langmem import create_memory_store_manager
#If you want the agent to decide what to remember rather than writing to the store manually, add LangMem:
#LangMem prompts an LLM to extract semantic facts from conversations and writes them into AsyncPostgresStore; retrieval is pure vector search over the same store.

memory_manager = create_memory_store_manager(
    "openai:gpt-4.1-mini",
    namespace=("memories", "{user_id}"),   # per-user partition
    store=pg_store,
)

#LangMem writes through the LangGraph BaseStore interface, so it continues to work against AsyncQdrantStore provided the index= config is set — which it is in §5. The store's own docs demonstrate semantic retrieval on exactly this interface:

#python
#store.put(("memories", "alice"), "m1", {"text": "Alice loves hiking"})
#for hit in store.search(("memories", "alice"), query="food preferences"):
#    print(hit.key, hit.score, hit.value)
#That is the same search(namespace, query=…) call LangMem makes internally. Two caveats worth pinning in memory.md:#

#Embedding model must match at read and write. If you change EMBEDDING_MODEL, recreate the collection — Qdrant rejects vectors whose dimension differs from the collection's dims.

#Community reports of LangMem+Qdrant friction exist; they trace to a missing index= config (store falls back to filter-only retrieval, so query= returns no scored hits) rather than a hard incompatibility. The §5 config avoids this by always passing index.