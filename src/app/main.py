import logging
import time
import uuid

import httpx
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from redis.asyncio import Redis

from app.api.routes.chat import router as chat_router
from app.core.config import get_settings
from app.core.database import AsyncSessionLocal, engine
from app.core.init_db import init_db
from app.core.seed import seed_knowledge


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):

    settings = get_settings()

    logger.info("Agent API 正在启动")

    # 初始化 PostgreSQL
    await init_db()

    async with AsyncSessionLocal() as db:
        await seed_knowledge(db)

    # 初始化 Redis
    redis = Redis.from_url(
        settings.REDIS_URL,
        decode_responses=True
    )

    await redis.ping()

    app.state.redis = redis

    # 创建共享 HTTP 客户端
    app.state.http_client = httpx.AsyncClient(
        timeout=httpx.Timeout(60.0)
    )

    logger.info("PostgreSQL 初始化成功")
    logger.info("Redis 连接成功")
    logger.info("Agent API 启动完成")

    yield

    logger.info("Agent API 正在关闭")

    await app.state.http_client.aclose()
    await app.state.redis.aclose()

    await engine.dispose()

    logger.info("资源释放完成")


def create_app():

    settings = get_settings()

    app = FastAPI(
        title=settings.APP_NAME,
        version="1.0.0",
        lifespan=lifespan
    )

    @app.middleware("http")
    async def request_middleware(
        request: Request,
        call_next
    ):

        request_id = str(uuid.uuid4())

        request.state.request_id = request_id

        start = time.perf_counter()

        response = await call_next(request)

        elapsed = time.perf_counter() - start

        response.headers["X-Request-ID"] = request_id

        logger.info(
            "%s %s status=%s elapsed=%.3fs request_id=%s",
            request.method,
            request.url.path,
            response.status_code,
            elapsed,
            request_id
        )

        return response

    @app.get("/health", tags=["System"])
    async def health():
        return {
            "status": "ok",
            "service": settings.APP_NAME
        }

    app.include_router(
        chat_router,
        prefix="/api/v1"
    )

    return app


app = create_app()