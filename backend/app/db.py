from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.ext.asyncio import async_scoped_session
from sqlalchemy.orm import sessionmaker
from asyncio import current_task
from . import models

# Create async engine
engine = create_async_engine(
    "sqlite+aiosqlite:///app.db",
    echo=True,
)

# Create async session factory
async_session_factory = async_sessionmaker(
    engine,
    expire_on_commit=False,
)

# Create async scoped session
async_session = async_scoped_session(
    async_session_factory,
    scopefunc=current_task,
)

# Get session function
async def get_session() -> AsyncSession:
    async with async_session() as session:
        yield session

# Create tables function
async def create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(models.Base.metadata.create_all)

# Drop tables function (for testing)
async def drop_tables():
    async with engine.begin() as conn:
        await conn.run_sync(models.Base.metadata.drop_all)