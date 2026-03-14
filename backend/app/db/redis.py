from app.config import settings
import logging

class RedisClient:
    def __init__(self):
        self.redis = None

    async def connect(self):
        try:
            # 只有在配置了 Redis URL 时才尝试连接
            if settings.REDIS_URL:
                import redis.asyncio as redis
                self.redis = redis.from_url(
                    settings.REDIS_URL, 
                    encoding="utf-8", 
                    decode_responses=True
                )
                await self.redis.ping()
        except ImportError:
            logging.warning("⚠️  redis-py 模块未安装，缓存功能将被禁用")
        except Exception as e:
            logging.warning(f"⚠️  Redis 连接失败: {e}")
            self.redis = None

    async def disconnect(self):
        if self.redis:
            await self.redis.close()

redis_client = RedisClient()
