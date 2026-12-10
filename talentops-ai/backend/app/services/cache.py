import json
from redis.asyncio import Redis
from redis.exceptions import RedisError
from app.core.config import settings

_memory: dict[str, str] = {}
_client: Redis | None = None

async def get_cache(key: str):
    global _client
    try:
        _client = _client or Redis.from_url(settings.redis_url, decode_responses=True)
        value = await _client.get(key)
        return json.loads(value) if value else None
    except RedisError:
        raw = _memory.get(key)
        return json.loads(raw) if raw else None

async def set_cache(key: str, value: dict, ttl: int = 90):
    global _client
    raw = json.dumps(value)
    try:
        _client = _client or Redis.from_url(settings.redis_url, decode_responses=True)
        await _client.set(key, raw, ex=ttl)
    except RedisError:
        _memory[key] = raw
