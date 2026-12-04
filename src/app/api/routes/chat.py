from fastapi import APIRouter, Depends, Request

from app.api.deps import get_agent_service
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.agent_service import AgentService


router = APIRouter(
    prefix="/chat",
    tags=["Agent Chat"]
)


@router.post("", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    request: Request,
    service: AgentService = Depends(get_agent_service)
):
    return await service.chat(
        request=payload,
        request_id=request.state.request_id
    )