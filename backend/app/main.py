import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from app.api import agents_router, certificates_router, users_router
from app.core.config import settings
from app.core.database import init_db
from app.core.redis import close_redis, get_redis, publish_event
from app.grpc.server import serve_grpc


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    grpc_task = asyncio.create_task(serve_grpc())
    yield
    grpc_task.cancel()
    await close_redis()


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(agents_router)
app.include_router(users_router)
app.include_router(certificates_router)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.websocket("/ws/events")
async def websocket_events(websocket: WebSocket):
    await websocket.accept()
    r = await get_redis()
    pubsub = r.pubsub()
    await pubsub.subscribe("commands", "agent:events")
    async def forward():
        async for message in pubsub.listen():
            if message["type"] == "message":
                await websocket.send_text(message["data"])
    try:
        await forward()
    except WebSocketDisconnect:
        await pubsub.unsubscribe()
