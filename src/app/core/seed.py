from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.knowledge import KnowledgeDocument


SEED_DOCUMENTS = [
    (
        "knowledge_001",
        "RAG 是检索增强生成技术，"
        "通过从外部知识库检索相关信息，"
        "将检索结果作为上下文提供给大语言模型。"
    ),
    (
        "knowledge_002",
        "Python Agent 通常包含规划模块、"
        "工具调用模块、记忆模块和执行模块。"
    ),
    (
        "knowledge_003",
        "FastAPI 是基于 ASGI 的 Python Web 框架，"
        "支持异步接口、依赖注入和自动生成 OpenAPI 文档。"
    ),
    (
        "knowledge_004",
        "Redis 可以保存 Agent 最近的对话消息，"
        "通过 TTL 控制会话记忆的有效时间。"
    ),
    (
        "knowledge_005",
        "PostgreSQL 适合保存 Agent 的长期会话记录、"
        "用户数据和知识库文档。"
    ),
    (
        "knowledge_006",
        "MCP 是 Model Context Protocol 的缩写，"
        "用于标准化 AI 应用与外部工具和数据源的连接。"
    ),
]


async def seed_knowledge(db: AsyncSession):
    for document_id, content in SEED_DOCUMENTS:
        existing = await db.get(
            KnowledgeDocument,
            document_id
        )

        if existing is None:
            db.add(
                KnowledgeDocument(
                    id=document_id,
                    content=content,
                    source="initial_seed"
                )
            )

    await db.commit()