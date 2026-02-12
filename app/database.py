import asyncio

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.exc import SQLAlchemyError

SYNC_DATABASE_URL = "postgresql://postgres:postgres@db:5432/media_db"
ASYNC_DATABASE_URL = "postgresql+asyncpg://postgres:postgres@db:5432/media_db"

# Session for the API (Async) ⚡
async_engine = create_async_engine(ASYNC_DATABASE_URL, echo=True, pool_pre_ping=True)
AsyncSessionLocal = async_sessionmaker(
    bind=async_engine, 
    class_=AsyncSession, 
    expire_on_commit=False,
)

# Session for the Worker (Sync) 👷‍♂️
sync_engine = create_engine(SYNC_DATABASE_URL)
SessionLocal = sessionmaker(
    autocommit=False, 
    autoflush=False, 
    bind=sync_engine
)

# Dependency for FastAPI
async def get_db():
    retries = 5
    while retries > 0:
        try:
            async with AsyncSessionLocal() as session:
                await session.execute(text("SELECT 1"))
                yield session
                break 
        except (SQLAlchemyError, ConnectionError):
            retries -= 1
            if retries == 0:
                raise 
            print(f"Database not ready... retrying ({retries} left)")
            await asyncio.sleep(2)