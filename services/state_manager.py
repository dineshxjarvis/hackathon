"""
State Manager for AgriFlow WhatsApp session tracking.
Provides async interfaces to get, set, and clear user state data.
Supports Redis storage (with 24-hour TTL) and transparently falls back to memory.
"""
import os
import json
import logging
import asyncio
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

# Configurable Redis URL
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
SESSION_TTL = 86400  # 24 hours in seconds

class MemoryStateManager:
    """In-memory state manager fallback"""
    def __init__(self):
        self._states: Dict[str, Dict[str, Any]] = {}
        logger.info("Initialized In-Memory State Manager fallback.")

    async def get_session(self, phone: str) -> Dict[str, Any]:
        """Fetch session data for a phone number"""
        return self._states.get(phone, {"state": "WELCOME", "data": {}})

    async def set_session(self, phone: str, data: Dict[str, Any]) -> None:
        """Update session data for a phone number"""
        self._states[phone] = data

    async def clear_session(self, phone: str) -> None:
        """Clear session for a phone number"""
        if phone in self._states:
            del self._states[phone]


class RedisStateManager:
    """Redis state manager using redis.asyncio"""
    def __init__(self, redis_url: str):
        self.redis_url = redis_url
        self.client = None
        self._fallback = None
        logger.info(f"Connecting to Redis at {redis_url}...")

    async def connect(self) -> bool:
        """Attempt to connect to Redis. Returns True if successful, False otherwise."""
        try:
            import redis.asyncio as aioredis
            self.client = aioredis.from_url(
                self.redis_url, 
                encoding="utf-8", 
                decode_responses=True,
                socket_connect_timeout=2.0
            )
            # Ping to verify connection works
            await self.client.ping()
            logger.info("✓ Successfully connected to Redis.")
            return True
        except Exception as e:
            logger.warning(f"⚠ Redis connection failed: {e}. Falling back to in-memory state manager.")
            self.client = None
            self._fallback = MemoryStateManager()
            return False

    async def get_session(self, phone: str) -> Dict[str, Any]:
        """Fetch session data for a phone number"""
        if self._fallback:
            return await self._fallback.get_session(phone)
        
        try:
            key = f"agriflow:session:{phone}"
            data = await self.client.get(key)
            if data:
                return json.loads(data)
        except Exception as e:
            logger.error(f"Error reading from Redis: {e}. Using temporary in-memory fallback.")
            if not self._fallback:
                self._fallback = MemoryStateManager()
            return await self._fallback.get_session(phone)

        # Default initial session
        return {"state": "WELCOME", "data": {}}

    async def set_session(self, phone: str, data: Dict[str, Any]) -> None:
        """Update session data for a phone number with TTL"""
        if self._fallback:
            await self._fallback.set_session(phone, data)
            return

        try:
            key = f"agriflow:session:{phone}"
            serialized = json.dumps(data)
            await self.client.setex(key, SESSION_TTL, serialized)
        except Exception as e:
            logger.error(f"Error writing to Redis: {e}. Using temporary in-memory fallback.")
            if not self._fallback:
                self._fallback = MemoryStateManager()
            await self._fallback.set_session(phone, data)

    async def clear_session(self, phone: str) -> None:
        """Clear session for a phone number"""
        if self._fallback:
            await self._fallback.clear_session(phone)
            return

        try:
            key = f"agriflow:session:{phone}"
            await self.client.delete(key)
        except Exception as e:
            logger.error(f"Error deleting from Redis: {e}. Using temporary in-memory fallback.")
            if not self._fallback:
                self._fallback = MemoryStateManager()
            await self._fallback.clear_session(phone)


async def create_state_manager() -> RedisStateManager:
    """Factory to create and initialize the state manager"""
    manager = RedisStateManager(REDIS_URL)
    await manager.connect()
    return manager
