from app.core.database import engine
from app.models import Base


async def init_db():
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)