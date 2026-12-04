import httpx

from app.core.config import Settings


class LLMService:

    def __init__(
        self,
        client: httpx.AsyncClient,
        settings: Settings
    ):
        self.client = client
        self.settings = settings

    async def chat(
        self,
        messages: list[dict],
        temperature: float = 0.3,
        max_tokens: int = 1200
    ) -> str:

        if not self.settings.AMD_API_KEY:
            raise RuntimeError(
                "AMD_API_KEY 未配置，请检查 .env 文件"
            )

        base_url = self.settings.AMD_BASE_URL.rstrip("/")
        path = self.settings.AMD_CHAT_COMPLETIONS_PATH

        url = f"{base_url}/{path.lstrip('/')}"

        headers = {
            "Authorization": (
                f"Bearer {self.settings.AMD_API_KEY}"
            ),
            "Content-Type": "application/json"
        }

        payload = {
            "model": self.settings.AMD_MODEL,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }

        response = await self.client.post(
            url,
            headers=headers,
            json=payload
        )

        response.raise_for_status()

        data = response.json()

        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError(
                f"模型响应格式不符合预期：{data}"
            ) from exc