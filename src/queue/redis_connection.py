from arq import create_pool
from arq.connections import RedisSettings

from src.config.config import config


async def create_redis_pool():
    redis_settings = RedisSettings.from_dsn(config.REDIS_URL)

    redis_pool = await create_pool(redis_settings)

    return redis_pool