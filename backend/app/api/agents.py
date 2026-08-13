from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import require_role
from app.core.database import get_session
from app.core.redis import get_all_agents, publish_event
from app.models.endpoint import Agent
from app.models.forensic import CommandHistory
from app.models.user import User

router = APIRouter(prefix="/agents", tags=["agents"])


@router.get("")
async def list_agents(
    session: AsyncSession = Depends(get_session),
    user: User = Depends(require_role("viewer", "operator", "admin")),
):
    result = await session.execute(select(Agent))
    agents = result.scalars().all()
    live = await get_all_agents()
    return [
        {
            **{c.name: getattr(a, c.name) for c in Agent.__table__.columns},
            "live_state": live.get(a.id),
        }
        for a in agents
    ]


@router.get("/{agent_id}")
async def get_agent(
    agent_id: str,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(require_role("viewer", "operator", "admin")),
):
    agent = await session.get(Agent, agent_id)
    if not agent:
        raise HTTPException(404, "Agent not found")
    return agent


@router.post("/{agent_id}/command")
async def send_command(
    agent_id: str,
    action: str,
    payload: str | None = None,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(require_role("operator", "admin")),
):
    agent = await session.get(Agent, agent_id)
    if not agent:
        raise HTTPException(404, "Agent not found")
    await publish_event("commands", {
        "agent_id": agent_id,
        "action": action,
        "payload": payload,
    })
    return {"status": "queued", "agent_id": agent_id, "action": action}


@router.get("/{agent_id}/history")
async def command_history(
    agent_id: str,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(require_role("viewer", "operator", "admin")),
):
    result = await session.execute(
        select(CommandHistory)
        .where(CommandHistory.agent_id == agent_id)
        .order_by(CommandHistory.created_at.desc())
        .limit(100)
    )
    return result.scalars().all()
