from langgraph.checkpoint.redis.aio import AsyncRedisSaver
#AsyncRedisSaver provides thread-level persistence: every thread_id keeps its own message history,
# so a logged-in user can resume a conversation across requests.
redis_checkpointer = AsyncRedisSaver.from_conn_string(
    "redis://127.0.0.1:6379/0",
    ttl={"default_ttl": 1440},   # minutes
)


async def setup() -> None:
    """Create Redis indices once before first use."""
    await redis_checkpointer.asetup()
