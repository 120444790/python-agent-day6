import json

from redis.asyncio import Redis


class MemoryService:

    def __init__(
        self,
        redis: Redis,
        ttl: int = 86400
    ):
        self.redis = redis
        self.ttl = ttl

    def _key(self, conversation_id: str) -> str:
        return f"agent:memory:{conversation_id}"

    async def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str
    ):
        key = self._key(conversation_id)

        message = json.dumps(
            {
                "role": role,
                "content": content
            },
            ensure_ascii=False
        )

        await self.redis.rpush(key, message)

        # 只保留最近 20 条消息
        await self.redis.ltrim(key, -20, -1)

        await self.redis.expire(key, self.ttl)

    async def get_history(
        self,
        conversation_id: str
    ) -> list[dict]:

        key = self._key(conversation_id)

        messages = await self.redis.lrange(key, 0, -1)

        return [
            json.loads(message)
            for message in messages
        ]

    async def clear(self, conversation_id: str):
        await self.redis.delete(
            self._key(conversation_id)
        )