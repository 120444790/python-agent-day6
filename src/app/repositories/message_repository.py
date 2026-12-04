from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.message import Message


class MessageRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self,
        message_id: str,
        conversation_id: str,
        role: str,
        content: str,
    ):
        message = Message(
            id=message_id,
            conversation_id=conversation_id,
            role=role,
            content=content
        )

        self.db.add(message)
        await self.db.flush()

        return message

    async def list_by_conversation(
        self,
        conversation_id: str,
        limit: int = 20
    ):
        statement = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.desc())
            .limit(limit)
        )

        result = await self.db.execute(statement)

        messages = list(result.scalars().all())

        return list(reversed(messages))