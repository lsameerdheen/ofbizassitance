# agent_builder.py
from __future__ import annotations

import os

import logging
from contextlib import AsyncExitStack

from langchain.embeddings import init_embeddings
from langgraph.checkpoint.redis.aio import AsyncRedisSaver

from config import CONFIG

logger = logging.getLogger(__name__)


class MemoryHandles:
    """Owns both memory async-contexts:
      - redis_cp  : short-term, thread-scoped checkpointer
      - ltm_store : long-term, cross-thread Qdrant store (best-effort)
    """

    def __init__(self) -> None:
        self._stack = AsyncExitStack()
        self.redis_cp: AsyncRedisSaver | None = None
        self.ltm_store = None

    async def __aenter__(self) -> "MemoryHandles":
        # ---------- short-term: Redis ----------
        self.redis_cp = await self._stack.enter_async_context(
            AsyncRedisSaver.from_conn_string(
                CONFIG.redis_url,
                ttl={"default_ttl": 1440},  # minutes
            )
        )
        await self.redis_cp.asetup()

        # ---------- long-term: Qdrant (best-effort) ----------
        try:
            from langgraph.store.qdrant import AsyncQdrantStore  # type: ignore

            index_cfg = {
                "dims": CONFIG.embedding_dims,
                "embed": init_embeddings(CONFIG.embedding_model),
                "fields": ["text"],
            }
            self.ltm_store = await self._stack.enter_async_context(
                AsyncQdrantStore.from_url(
                    url=CONFIG.qdrant_url,
                    api_key=CONFIG.qdrant_api_key,
                    collection_name=CONFIG.qdrant_collection,
                    index=index_cfg,
                    timeout=int(os.getenv("QDRANT_TIMEOUT", "60")),
                    check_compatibility=False,
                )
            )
            try:
                await self.ltm_store.setup()
            except Exception as exc:
                logging.getLogger(__name__).warning(
                    "Qdrant store setup failed (continuing without index setup): %s", exc
                )
        except Exception as exc:
            logger.warning("Qdrant long-term store unavailable (continuing): %s", exc)
            self.ltm_store = None

        return self

    async def __aexit__(self, *exc) -> bool:
        return await self._stack.__aexit__(*exc)
