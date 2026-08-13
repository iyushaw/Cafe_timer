import json
from typing import Any

import redis.asyncio as aioredis

from app.core.config import settings

_redis: aioredis.Redis | None = None


async def get_redis() -> aioredis.Redis:
    global _redis
    if _redis is None:
        _redis = aioredis.from_url(settings.redis_url, decode_responses=True)
    return _redis


async def close_redis():
    global _redis
    if _redis:
        await _redis.close()
        _redis = None


async def publish_event(channel: str, event: dict[str, Any]):
    r = await get_redis()
    await r.publish(channel, json.dumps(event))


async def set_agent_state(agent_id: str, state: dict[str, Any]):
    r = await get_redis()
    await r.hset(f"agent:{agent_id}", mapping=state)
    await r.expire(f"agent:{agent_id}", 120)


async def get_agent_state(agent_id: str) -> dict[str, Any] | None:
    r = await get_redis()
    data = await r.hgetall(f"agent:{agent_id}")
    return data if data else None


async def get_all_agents() -> dict[str, dict[str, Any]]:
    r = await get_redis()
    result = {}
    cursor = 0
    while True:
        cursor, keys = await r.scan(cursor, match="agent:*", count=100)
        for key in keys:
            agent_id = key.split(":", 1)[1]
            data = await r.hgetall(key)
            if data:
                result[agent_id] = data
        if cursor == 0:
            break
    return result
