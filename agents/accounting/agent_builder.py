# agent_builder.py
from __future__ import annotations

from contextlib import AsyncExitStack

from langchain.embeddings import init_embeddings
from langgraph.checkpoint.redis.aio import AsyncRedisSaver
from langgraph.store.qdrant import AsyncQdrantStore   # ← replaces AsyncPostgresStore

from config import CONFIG


class MemoryHandles:
    """
    Owns both memory async-contexts:

      • redis_cp  — short-term, thread-scoped checkpointer
      • ltm_store — long-term, cross-thread Qdrant stor
                    
    """

    def __init__(self) -> None:
        self._stack = AsyncExitStack()
        self.redis_cp: AsyncRedisSaver | None = None
        self.ltm_store: AsyncQdrantStore | None = None

    async def __aenter__(self) -> "MemoryHandles":
        # ---------- short-term: Redis ----------
        self.redis_cp = await self._stack.enter_async_context(
            AsyncRedisSaver.from_conn_string(
                CONFIG.redis_url,
                ttl={"default_ttl": 1440},          # minutes
            )
        )
        await self.redis_cp.asetup()

        # ---------- long-term: Qdrant ----------
        try:
            index_cfg = {
                "dims": CONFIG.embedding_dims,
                "embed": init_embeddings(CONFIG.embedding_model),
                "fields": ["text"],                     # embed only the `text` field
                "distance": "cosine",                   # optional: cosine | dot | euclid | manhattan
            }

            store_kwargs = {"index": index_cfg}
            if CONFIG.qdrant_api_key:
                store_kwargs["api_key"] = CONFIG.qdrant_api_key

            self.ltm_store = await self._stack.enter_async_context(
                AsyncQdrantStore.from_url(
                    CONFIG.qdrant_url,
                    collection_name=CONFIG.qdrant_collection,
                    **store_kwargs,
                )
            )
            try:
                await self.ltm_store.setup()                    # creates collection + payload indexes
            except Exception as exc:
                # Qdrant may be reachable but slow/incompatible for index setup
                # (e.g. version mismatch/timeouts). Keep the store handle; memory
                # operations degrade gracefully rather than blocking agent startup.
                import logging
                logging.getLogger(__name__).warning("Qdrant store setup failed (continuing without index setup): %s", exc)
        except Exception as exc:
            import logging
            logging.getLogger(__name__).warning("Qdrant store init failed (continuing without long-term store): %s", exc)
            self.ltm_store = None

        return self

    async def __aexit__(self, *exc) -> None:
        await self._stack.aclose()

    @property
    def quatrant_store(self) -> AsyncQdrantStore:
        return self.ltm_store  # type: ignore[return-value]
    @property
    def redis_checkpointer(self) -> AsyncRedisSaver:
        return self.redis_cp  # type: ignore[return-value]
    
    async def build_store(self) -> tuple[AsyncQdrantStore, AsyncRedisSaver] :
        # NOTE: the P2P blueprint calls this without entering the async context,
        # which returns None for both handles. Initialise lazily so Redis/Qdrant
        # persistence actually works (see GENERATION_REPORT.md D-6).
        if self.redis_cp is None or self.ltm_store is None:
            await self.__aenter__()
        return self.ltm_store ,self.redis_cp  # type: ignore[return-value]