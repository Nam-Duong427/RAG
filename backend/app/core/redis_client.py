import redis
from redis.connection import ConnectionPool
from app.core.config import settings
import logging
from typing import Optional
import time

logger = logging.getLogger(__name__)

class RedisClient:
    def __init__(self):
        self.pool: Optional[ConnectionPool] = None
        self.client: Optional[redis.Redis] = None
        self.connected = False
        self._connect()

    def _connect(self):
        try:
            self.pool = ConnectionPool(
                host=settings.redis_host,
                port=settings.redis_port,
                db=settings.redis_db,
                decode_responses=False,
                max_connections=10
            )
            self.client = redis.Redis(connection_pool=self.pool)
            self.client.ping()
            self.connected = True
            logger.info("Redis connection established")
        except Exception as e:
            logger.warning(f"Redis connection failed: {e}. Running without cache.")
            self.connected = False

    def reconnect_with_backoff(self, max_retries: int = 3):
        for attempt in range(max_retries):
            try:
                wait_time = 2 ** attempt
                logger.info(f"Attempting Redis reconnection (attempt {attempt + 1}/{max_retries})")
                time.sleep(wait_time)
                self._connect()
                if self.connected:
                    return True
            except Exception as e:
                logger.warning(f"Reconnection attempt {attempt + 1} failed: {e}")
        return False

    def get(self, key: str) -> Optional[bytes]:
        if not self.connected:
            return None
        try:
            return self.client.get(key)
        except Exception as e:
            logger.warning(f"Redis get failed: {e}")
            self.connected = False
            return None

    def set(self, key: str, value: bytes, ttl: int):
        if not self.connected:
            return False
        try:
            self.client.setex(key, ttl, value)
            return True
        except Exception as e:
            logger.warning(f"Redis set failed: {e}")
            self.connected = False
            return False

    def delete(self, pattern: str):
        if not self.connected:
            return False
        try:
            keys = self.client.keys(pattern)
            if keys:
                self.client.delete(*keys)
            return True
        except Exception as e:
            logger.warning(f"Redis delete failed: {e}")
            self.connected = False
            return False

    def close(self):
        if self.client:
            self.client.close()
        if self.pool:
            self.pool.disconnect()

redis_client = RedisClient()
