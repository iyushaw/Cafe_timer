import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import get_current_user, require_role
from app.core.database import get_session
from app.models.analytics import EventLog
from app.models.user import User

router = APIRouter(prefix="/users", tags=["users"])


def _extract_cert_serial(request: Request) -> str:
    header = request.headers.get("X-SSL-Client-Cert", "")
    if not header:
        return "unknown"
    serial = header.split("Serial Number:")[-1].split("\n")[0].strip()
    return serial or "unknown"


async def _audit_log(
    session: AsyncSession,
    action: str,
    actor: str,
    target: str,
    detail: str | None = None,
):
    log = EventLog(
        id=str(uuid.uuid4()),
        agent_id=actor,
        event_type=f"user.{action}",
        severity="info",
        description=f"{action} user {target}",
        raw_data=detail,
    )
    session.add(log)
    await session.commit()


class UserCreate(BaseModel):
    client_id: str
    display_name: str
    email: str | None = None
    password: str | None = None
    role: str = "operator"
    project_id: str | None = None


class UserUpdate(BaseModel):
    display_name: str | None = None
    email: str | None = None
    role: str | None = None
    project_id: str | None = None


@router.get("/me")
async def get_current_user_info(
    user: User = Depends(get_current_user),
):
    return user


@router.get("")
async def list_users(
    request: Request,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(require_role("admin")),
):
    result = await session.execute(select(User).order_by(User.created_at.desc()))
    return result.scalars().all()


@router.get("/{user_id}")
async def get_user(
    user_id: str,
    request: Request,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(require_role("admin")),
):
    u = await session.get(User, user_id)
    if not u:
        raise HTTPException(404, "User not found")
    return u


@router.post("", status_code=201)
async def create_user(
    body: UserCreate,
    request: Request,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(require_role("admin")),
):
    existing = await session.execute(
        select(User).where(User.client_id == body.client_id)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(409, "client_id already exists")

    u = User(
        id=str(uuid.uuid4()),
        client_id=body.client_id,
        display_name=body.display_name,
        email=body.email,
        role=body.role,
        project_id=body.project_id,
    )
    if body.password:
        import hashlib
        u.password_hash = hashlib.sha256(body.password.encode()).hexdigest()

    session.add(u)
    await session.commit()
    await session.refresh(u)

    actor = _extract_cert_serial(request)
    await _audit_log(session, "create", actor, u.client_id, body.model_dump_json())

    return u


@router.put("/{user_id}")
async def update_user(
    user_id: str,
    body: UserUpdate,
    request: Request,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(require_role("admin")),
):
    u = await session.get(User, user_id)
    if not u:
        raise HTTPException(404, "User not found")

    changed = {}
    for field in ("display_name", "email", "role", "project_id"):
        val = getattr(body, field)
        if val is not None:
            setattr(u, field, val)
            changed[field] = val

    await session.commit()
    await session.refresh(u)

    actor = _extract_cert_serial(request)
    if changed:
        await _audit_log(session, "update", actor, u.client_id, str(changed))

    return u


@router.delete("/{user_id}")
async def delete_user(
    user_id: str,
    request: Request,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(require_role("admin")),
):
    u = await session.get(User, user_id)
    if not u:
        raise HTTPException(404, "User not found")

    actor = _extract_cert_serial(request)
    await _audit_log(session, "delete", actor, u.client_id)

    await session.delete(u)
    await session.commit()

    return {"status": "deleted", "user_id": user_id}
