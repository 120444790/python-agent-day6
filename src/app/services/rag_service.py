from app.repositories.knowledge_repository import (
    KnowledgeRepository,
)


class RAGService:

    def __init__(
        self,
        knowledge_repository: KnowledgeRepository
    ):
        self.repository = knowledge_repository

    async def retrieve(
        self,
        query: str,
        top_k: int = 3
    ) -> list[dict]:

        documents = await self.repository.search(
            query=query,
            top_k=top_k
        )

        return [
            {
                "id": document.id,
                "content": document.content,
                "source": document.source
            }
            for document in documents
        ]

    async def build_context(
        self,
        query: str,
        top_k: int = 3
    ) -> tuple[str, list[dict]]:

        documents = await self.retrieve(
            query=query,
            top_k=top_k
        )

        context = "\n\n".join(
            item["content"]
            for item in documents
        )

        return context, documents