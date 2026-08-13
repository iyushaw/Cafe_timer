import uuid

import httpx
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_session
from app.models.user import User

router = APIRouter(prefix="/certificates", tags=["certificates"])


class GenerateRequest(BaseModel):
    common_name: str


@router.post("/generate")
async def generate_client_cert(
    req: GenerateRequest,
    session: AsyncSession = Depends(get_session),
):
    if not req.common_name.strip():
        raise HTTPException(422, "common_name is required")

    client_id = f"/C=XX/ST=State/L=City/O=EEO/CN={req.common_name.strip()}"

    existing = await session.execute(
        select(User).where(User.client_id == client_id)
    )
    if existing.scalar_one_or_none() is None:
        count = await session.execute(select(User))
        is_first = count.scalar() is None

        user = User(
            id=str(uuid.uuid4()),
            client_id=client_id,
            display_name=req.common_name.strip(),
            role="admin" if is_first else "operator",
        )
        session.add(user)
        await session.commit()

    server_url = settings.cert_server_url.rstrip("/")

    async with httpx.AsyncClient(timeout=35) as client:
        try:
            resp = await client.post(
                f"{server_url}/",
                json={"common_name": req.common_name},
            )
        except httpx.RequestError as e:
            raise HTTPException(
                503,
                f"Certificate server unreachable: {e}",
            )

    if resp.status_code != 200:
        try:
            detail = resp.json().get("error", resp.text)
        except Exception:
            detail = resp.text
        raise HTTPException(resp.status_code, detail)

    return Response(
        content=resp.content,
        media_type="application/x-pkcs12",
        headers={
            "Content-Disposition":
                f'attachment; filename="{req.common_name}.p12"',
        },
    )
