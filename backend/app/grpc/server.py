import asyncio
import json
import uuid
from datetime import datetime, timezone

from app.core.config import settings
from app.core.redis import get_redis, set_agent_state, publish_event
from app.grpc import eeo_pb2


class AgentConnection:
    def __init__(self, agent_id: str, writer: asyncio.StreamWriter):
        self.agent_id = agent_id
        self.writer = writer
        self.last_heartbeat: float = 0.0


_active_connections: dict[str, AgentConnection] = {}


async def handle_agent(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
    # Read first message — agent identification
    try:
        raw = await reader.readexactly(4)
    except (asyncio.IncompleteReadError, ConnectionError):
        writer.close()
        return

    try:
        payload, _ = eeo_pb2.unframe_message(raw)
    except ValueError:
        writer.close()
        return

    ident = json.loads(payload.decode())
    agent_id = ident.get("agent_id", str(uuid.uuid4()))
    conn = AgentConnection(agent_id, writer)
    _active_connections[agent_id] = conn

    await publish_event("agent:events", {
        "event": "connected",
        "agent_id": agent_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })

    try:
        buffer = b""
        while True:
            chunk = await reader.read(4096)
            if not chunk:
                break
            buffer += chunk
            while len(buffer) >= 4:
                try:
                    payload, buffer = eeo_pb2.unframe_message(buffer)
                except ValueError:
                    break
                await process_message(agent_id, payload)
    except (ConnectionError, asyncio.CancelledError):
        pass
    finally:
        _active_connections.pop(agent_id, None)
        await publish_event("agent:events", {
            "event": "disconnected",
            "agent_id": agent_id,
        })
        writer.close()


async def process_message(agent_id: str, payload: bytes):
    msg = json.loads(payload.decode())
    msg_type = msg.get("type", "heartbeat")

    if msg_type == "heartbeat":
        await set_agent_state(agent_id, {
            "hostname": msg.get("hostname", ""),
            "cpu_percent": str(msg.get("cpu_percent", 0)),
            "ram_percent": str(msg.get("ram_percent", 0)),
            "active_user": msg.get("active_user", ""),
            "last_seen": datetime.now(timezone.utc).isoformat(),
            "connection_state": "connected",
        })

    elif msg_type == "ack":
        pass


async def send_command(agent_id: str, action: str, payload: bytes = b""):
    conn = _active_connections.get(agent_id)
    if not conn:
        raise ConnectionError(f"Agent {agent_id} not connected")

    cmd_id = str(uuid.uuid4())
    cmd = eeo_pb2.encode_command(
        command_id=cmd_id,
        action=eeo_pb2.ACTION_NAMES,
        payload=payload,
    )
    frame = eeo_pb2.frame_message(cmd)
    conn.writer.write(frame)
    await conn.writer.drain()


async def serve_grpc():
    server = await asyncio.start_server(
        handle_agent,
        settings.grpc_host,
        settings.grpc_port,
    )
    addr = server.sockets[0].getsockname()
    print(f"[gRPC] Agent stream server listening on {addr[0]}:{addr[1]}")
    async with server:
        await server.serve_forever()
