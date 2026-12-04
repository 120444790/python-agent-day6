from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    conversation_id: str | None = None

    query: str = Field(
        min_length=2,
        max_length=2000
    )

    top_k: int = Field(
        default=3,
        ge=1,
        le=10
    )


class ChatResponse(BaseModel):
    conversation_id: str

    answer: str

    sources: list[dict]

    request_id: str