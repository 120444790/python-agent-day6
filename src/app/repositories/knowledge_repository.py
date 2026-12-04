from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.knowledge import KnowledgeDocument


class KnowledgeRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def search(
        self,
        query: str,
        top_k: int = 3
    ) -> list[KnowledgeDocument]:

        keywords = [
            word.strip()
            for word in query.split()
            if len(word.strip()) >= 2
        ]

        if not keywords:
            return []

        conditions = [
            KnowledgeDocument.content.ilike(f"%{word}%")
            for word in keywords
        ]

        statement = (
            select(KnowledgeDocument)
            .where(or_(*conditions))
            .limit(top_k)
        )

        result = await self.db.execute(statement)

        return list(result.scalars().all())

    async def create(
        self,
        document_id: str,
        content: str,
        source: str = "manual"
    ):
        document = KnowledgeDocument(
            id=document_id,
            content=content,
            source=source
        )

        self.db.add(document)
        await self.db.flush()

        return document