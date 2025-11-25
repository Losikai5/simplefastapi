from redis import asyncio as aioredis
from src.config import Config


JTI_EXPIRY = 3600

redis_client = aioredis.from_url(
    f"redis://{Config.REDIS_HOST}:{Config.REDIS_PORT}",
    encoding="utf-8",
    decode_responses=True
)

async def add_jti_to_blocklist(jti: str) -> None:
    await redis_client.setex(jti, JTI_EXPIRY, "revoked")

async def token_in_blocklist(jti: str) -> bool:
    return await redis_client.exists(jti)