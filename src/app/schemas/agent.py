from pydantic import BaseModel, Field


class AgentRequest(BaseModel):
    """Agent 请求参数"""

    query: str = Field(
        min_length=2,
        max_length=2000,
        description="用户输入的问题"
    )

    top_k: int = Field(
        default=3,
        ge=1,
        le=10,
        description="知识库检索数量"
    )


class AgentResponse(BaseModel):
    """Agent 响应数据"""

    answer: str

    sources: list[str]

    request_id: str