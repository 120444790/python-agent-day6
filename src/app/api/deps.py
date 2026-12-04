from fastapi import Request, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.config import get_settings
from app.services.agent_service import AgentService
from app.services.memory_service import MemoryService
from app.services.llm_service import LLMService


def get_agent_service(
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> AgentService:

    settings = get_settings()

    memory = MemoryService(
        redis=request.app.state.redis,
        ttl=settings.REDIS_TTL
    )

    llm = LLMService(
        client=request.app.state.http_client,
        settings=settings
    )

    return AgentService(
        db=db,
        memory=memory,
        llm=llm
    )