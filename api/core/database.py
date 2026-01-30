"""
Database connection management
"""

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from motor.motor_asyncio import AsyncIOMotorClient
import redis.asyncio as aioredis
from typing import AsyncGenerator
import logging

from api.core.config import settings

logger = logging.getLogger(__name__)

# SQLAlchemy Base
Base = declarative_base()

# PostgreSQL Engine
postgres_engine = create_async_engine(
    settings.postgres_async_url,
    echo=settings.DEBUG,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True
)

# Session factory
AsyncSessionLocal = async_sessionmaker(
    postgres_engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# MongoDB Client
mongo_client: AsyncIOMotorClient = None
mongo_db = None

# Redis Client
redis_client: aioredis.Redis = None


async def init_db():
    """Initialize database connections"""
    global mongo_client, mongo_db, redis_client
    
    try:
        # Initialize PostgreSQL tables
        async with postgres_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("PostgreSQL initialized")
        
        # Initialize MongoDB
        mongo_client = AsyncIOMotorClient(settings.mongo_url)
        mongo_db = mongo_client[settings.MONGO_DB]
        logger.info("MongoDB connected")
        
        # Initialize Redis
        redis_client = await aioredis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True
        )
        await redis_client.ping()
        logger.info("Redis connected")
        
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise


async def get_postgres_session() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for getting PostgreSQL session"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


def get_mongo_db():
    """Get MongoDB database instance"""
    return mongo_db


def get_redis():
    """Get Redis client instance"""
    return redis_client


async def close_db():
    """Close all database connections"""
    global mongo_client, redis_client
    
    if mongo_client:
        mongo_client.close()
        logger.info("MongoDB connection closed")
    
    if redis_client:
        await redis_client.close()
        logger.info("Redis connection closed")
    
    await postgres_engine.dispose()
    logger.info("PostgreSQL connection closed")
