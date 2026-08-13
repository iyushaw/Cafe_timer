from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.agent_factory import build_agent

router = APIRouter(prefix="/factory", tags=["factory"])


class BuildRequest(BaseModel):
    agent_id: str
    organization: str
    server_url: str
    tls_ca_pem: str
    tls_cert_pem: str
    tls_key_pem: str


@router.post("/build")
async def build_agent_binary(req: BuildRequest):
    try:
        binary = await build_agent(
            agent_id=req.agent_id,
            organization=req.organization,
            server_url=req.server_url,
            tls_ca_pem=req.tls_ca_pem,
            tls_cert_pem=req.tls_cert_pem,
            tls_key_pem=req.tls_key_pem,
        )
        from fastapi.responses import Response
        return Response(
            content=binary,
            media_type="application/octet-stream",
            headers={
                "Content-Disposition": f'attachment; filename="eeo-agent-{req.agent_id}.bin"'
            },
        )
    except Exception as e:
        raise HTTPException(500, f"Agent build failed: {e}")
