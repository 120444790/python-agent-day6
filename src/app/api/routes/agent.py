from fastapi import APIRouter, Depends, Request

from app.api.deps import get_agent_service
from app.schemas.agent import AgentRequest, AgentResponse
from app.services.agent_service import AgentService


router = APIRouter(
    prefix="/agent",
    tags=["Agent"]
)


@router.post("/chat", response_model=AgentResponse)
async def chat(
    payload: AgentRequest,
    request: Request,
    service: AgentService = Depends(get_agent_service)
):
    return await service.chat(
        request=payload,
        request_id=request.state.request_id
    )