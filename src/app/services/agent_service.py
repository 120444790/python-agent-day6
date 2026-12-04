import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.conversation_repository import (
    ConversationRepository,
)
from app.repositories.message_repository import (
    MessageRepository,
)
from app.repositories.knowledge_repository import (
    KnowledgeRepository,
)
from app.services.memory_service import MemoryService
from app.services.rag_service import RAGService
from app.services.llm_service import LLMService
from app.schemas.chat import ChatRequest, ChatResponse


class AgentService:

    def __init__(
        self,
        db: AsyncSession,
        memory: MemoryService,
        llm: LLMService,
    ):
        self.db = db

        self.conversations = ConversationRepository(db)
        self.messages = MessageRepository(db)

        self.rag = RAGService(
            KnowledgeRepository(db)
        )

        self.memory = memory
        self.llm = llm

    async def chat(
        self,
        request: ChatRequest,
        request_id: str
    ) -> ChatResponse:

        conversation_id = (
            request.conversation_id or str(uuid.uuid4())
        )

        # 1. 获取或创建会话
        conversation = await self.conversations.get(
            conversation_id
        )

        if conversation is None:
            await self.conversations.create(
                conversation_id
            )

        # 2. 获取历史记忆
        history = await self.memory.get_history(
            conversation_id
        )

        # Redis 丢失记忆时，从 PostgreSQL 恢复
        if not history:
            old_messages = (
                await self.messages.list_by_conversation(
                    conversation_id,
                    limit=20
                )
            )

            history = [
                {
                    "role": message.role,
                    "content": message.content
                }
                for message in old_messages
            ]

        # 3. RAG 检索
        context, sources = await self.rag.build_context(
            query=request.query,
            top_k=request.top_k
        )

        # 4. 构建 Prompt
        system_prompt = f"""
你是一个专业的 Python Agent 助手。

回答要求：
1. 优先根据提供的知识库上下文回答。
2. 如果上下文没有相关信息，明确说明。
3. 不要伪造知识库来源。
4. 使用中文回答。

知识库上下文：
{context if context else "当前没有检索到相关知识。"}
"""

        messages = [
            {
                "role": "system",
                "content": system_prompt
            }
        ]

        messages.extend(history[-20:])

        messages.append(
            {
                "role": "user",
                "content": request.query
            }
        )

        # 5. 调用 LLM
        answer = await self.llm.chat(messages)

        # 6. 保存消息
        await self.messages.create(
            message_id=str(uuid.uuid4()),
            conversation_id=conversation_id,
            role="user",
            content=request.query
        )

        await self.messages.create(
            message_id=str(uuid.uuid4()),
            conversation_id=conversation_id,
            role="assistant",
            content=answer
        )

        await self.db.commit()

        # 7. 更新 Redis 记忆
        await self.memory.add_message(
            conversation_id,
            "user",
            request.query
        )

        await self.memory.add_message(
            conversation_id,
            "assistant",
            answer
        )

        return ChatResponse(
            conversation_id=conversation_id,
            answer=answer,
            sources=sources,
            request_id=request_id
        )