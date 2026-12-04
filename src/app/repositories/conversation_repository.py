from sqlalchemy.ext.asyncio import AsyncSession

from app.models.conversation import Conversation


class ConversationRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, conversation_id: str):
        conversation = Conversation(
            id=conversation_id,
            title="新对话"
        )

        self.db.add(conversation)
        await self.db.flush()

        return conversation

    async def get(self, conversation_id: str):
        return await self.db.get(
            Conversation,
            conversation_id
        )