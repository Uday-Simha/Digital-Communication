from redis import Redis
from urllib.parse import quote_plus

# from core.conf import get_settings

def get_redis_connection():
    settings = get_settings()
    
    # Construct Redis URL
    if settings.redis_user and settings.redis_pass:
        redis_url = f"redis://:{quote_plus(settings.redis_pass)}@{settings.redis_host}:{settings.redis_port}/{settings.redis_base or 0}"
    else:
        redis_url = f"redis://{settings.redis_host}:{settings.redis_port}/{settings.redis_base or 0}"
    
    # Create and return Redis connection
    return Redis.from_url(redis_url, socket_timeout=settings.redis_timeout)
