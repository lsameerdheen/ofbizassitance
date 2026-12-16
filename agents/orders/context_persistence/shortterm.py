from langgraph.checkpoint.redis.aio import AsyncRedisSaver
#AsyncRedisSaver provides thread-level persistence: every thread_id keeps its own message history,
# so a logged-in user can resume a conversation across requests.
redis_checkpointer = AsyncRedisSaver.from_conn_string(
    "redis://localhost:8089",
    ttl={"default_ttl": 1440},   # minutes
)
await redis_checkpointer.asetup()   # creates indices once