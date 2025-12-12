from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncEngine
from sqlalchemy.orm import declarative_base
from src.config import Settings

settings = Settings()
engine: AsyncEngine = create_async_engine(
    settings.DATABASE_URL,
    future=True,
    pool_size=10,
    max_overflow=20,
)
async_session_maker = async_sessionmaker(bind=engine, expire_on_commit=False)
Base = declarative_base()

