"""
Bridges Redis pub/sub events into gRPC command streams for connected agents.
"""
import asyncio
import json

from app.core.redis import get_redis


async def command_bridge():
    r = await get_redis()
    pubsub = r.pubsub()
    await pubsub.subscribe("commands")
    async for message in pubsub.listen():
        if message["type"] == "message":
            data = json.loads(message["data"])
            # Forward to agent's gRPC stream
            agent_id = data.get("agent_id")
            if agent_id:
                # In production, look up the active gRPC stream for this agent
                # and enqueue the command
                pass
