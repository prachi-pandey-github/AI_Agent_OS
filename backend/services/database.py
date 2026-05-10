import os
import logging
from typing import Optional
import asyncio
import asyncpg
import redis.asyncio as redis
from qdrant_client import AsyncQdrantClient
from neo4j import AsyncGraphDatabase
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Manages connections to all databases used by the AI Agent OS."""
    
    def __init__(self):
        self.postgres: Optional[asyncpg.Pool] = None
        self.redis: Optional[redis.Redis] = None
        self.qdrant: Optional[AsyncQdrantClient] = None
        self.neo4j: Optional[AsyncGraphDatabase.driver] = None
    
    async def connect_postgres(self):
        """Connect to PostgreSQL database."""
        try:
            self.postgres = await asyncio.wait_for(
                asyncpg.create_pool(
                    host=os.getenv("POSTGRES_SERVER", "localhost"),
                    port=int(os.getenv("POSTGRES_PORT", 5432)),
                    user=os.getenv("POSTGRES_USER", "postgres"),
                    password=os.getenv("POSTGRES_PASSWORD", "postgres"),
                    database=os.getenv("POSTGRES_DB", "ai_agent_os"),
                    min_size=1,
                    max_size=10,
                    timeout=3.0
                ),
                timeout=5.0
            )
            logger.info("Connected to PostgreSQL")
        except asyncio.TimeoutError:
            logger.warning(f"Failed to connect to PostgreSQL: Connection timed out. The API will continue with degraded functionality.")
        except Exception as e:
            logger.warning(f"Failed to connect to PostgreSQL: {e}. The API will continue with degraded functionality.")
    
    async def connect_redis(self):
        """Connect to Redis database."""
        try:
            self.redis = redis.Redis(
                host=os.getenv("REDIS_HOST", "localhost"),
                port=int(os.getenv("REDIS_PORT", 6379)),
                db=0,
                decode_responses=True,
                socket_connect_timeout=3,
                socket_keepalive_options=None
            )
            # Test connection
            try:
                await asyncio.wait_for(self.redis.ping(), timeout=3.0)
            except asyncio.TimeoutError:
                raise Exception("Redis connection timed out")
            logger.info("Connected to Redis")
        except asyncio.TimeoutError:
            logger.warning(f"Failed to connect to Redis: Connection timed out. The API will continue with degraded functionality.")
        except Exception as e:
            logger.warning(f"Failed to connect to Redis: {e}. The API will continue with degraded functionality.")
    
    async def connect_qdrant(self):
        """Connect to Qdrant vector database."""
        try:
            self.qdrant = AsyncQdrantClient(
                host=os.getenv("QDRANT_HOST", "localhost"),
                port=int(os.getenv("QDRANT_PORT", 6333)),
                timeout=3.0
            )
            # Test connection by getting collections with timeout
            try:
                await asyncio.wait_for(self.qdrant.get_collections(), timeout=3.0)
            except asyncio.TimeoutError:
                raise Exception("Qdrant connection timed out")
            logger.info("Connected to Qdrant")
        except Exception as e:
            logger.warning(f"Failed to connect to Qdrant: {e}. The API will continue with degraded functionality.")
    
    async def connect_neo4j(self):
        """Connect to Neo4j graph database."""
        try:
            self.neo4j = AsyncGraphDatabase.driver(
                os.getenv("NEO4J_URI", "bolt://localhost:7687"),
                auth=(os.getenv("NEO4J_USER", "neo4j"), os.getenv("NEO4J_PASSWORD", "password")),
                connection_timeout=3.0
            )
            # Test connection
            try:
                await asyncio.wait_for(self.neo4j.verify_connectivity(), timeout=3.0)
            except asyncio.TimeoutError:
                raise Exception("Neo4j connection timed out")
            logger.info("Connected to Neo4j")
        except asyncio.TimeoutError:
            logger.warning(f"Failed to connect to Neo4j: Connection timed out. The API will continue with degraded functionality.")
        except Exception as e:
            logger.warning(f"Failed to connect to Neo4j: {e}. The API will continue with degraded functionality.")
    
    async def connect_all(self):
        """Connect to all databases."""
        await asyncio.gather(
            self.connect_postgres(),
            self.connect_redis(),
            self.connect_qdrant(),
            self.connect_neo4j(),
            return_exceptions=True
        )
        logger.info("Database connection attempt completed")
    
    async def close_all(self):
        """Close all database connections."""
        if self.postgres:
            await self.postgres.close()
        if self.redis:
            await self.redis.close()
        if self.qdrant:
            await self.qdrant.close()
        if self.neo4j:
            await self.neo4j.close()
        logger.info("Closed all database connections")

# Global database manager instance
db_manager = DatabaseManager()