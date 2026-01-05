# messageengine/consumer/redis_limiter.py

import time
import uuid
from typing import Optional, Tuple, Dict
from redis.asyncio import Redis
import os

# -----------------------------------------------------------------------------
# Redis client (singleton)
# -----------------------------------------------------------------------------

_redis: Optional[Redis] = None
_lua_sha: Optional[str] = None


def _get_redis() -> Redis:
    """
    Lazily create and return a singleton Redis asyncio client
    """
    global _redis
    if _redis is None:
        _redis = Redis(
            host=os.getenv("REDIS_HOST", "localhost"),
            port=int(os.getenv("REDIS_PORT", "6379")),
            db=int(os.getenv("REDIS_DB", "0")),
            decode_responses=True,
        )
    return _redis


# -----------------------------------------------------------------------------
# Lua script for atomic sliding window rate limiting
# -----------------------------------------------------------------------------
# KEYS[1] = provider_key
# KEYS[2] = scope_key
# ARGV:
#   1 = now_ms
#   2 = window_ms
#   3 = limit
#   4 = amount
#   5 = member
# -----------------------------------------------------------------------------

_LUA = r"""
local now = tonumber(ARGV[1])
local window = tonumber(ARGV[2])
local limit = tonumber(ARGV[3])
local amount = tonumber(ARGV[4])
local member = ARGV[5]

-- Cleanup expired entries
redis.call('ZREMRANGEBYSCORE', KEYS[1], 0, now - window)
redis.call('ZREMRANGEBYSCORE', KEYS[2], 0, now - window)

local pcount = redis.call('ZCARD', KEYS[1])
local scount = redis.call('ZCARD', KEYS[2])

-- Check if allowed
if (scount + amount) <= limit then
    redis.call('ZADD', KEYS[1], now, member)
    redis.call('ZADD', KEYS[2], now, member)

    redis.call('PEXPIRE', KEYS[1], window * 2)
    redis.call('PEXPIRE', KEYS[2], window * 2)

    return {1, scount + amount, pcount + amount}
end

-- Denied → calculate wait time
local earliest = redis.call('ZRANGE', KEYS[2], 0, 0, 'WITHSCORES')
local earliest_ms = 0
if earliest and #earliest == 2 then
    earliest_ms = tonumber(earliest[2])
end

return {0, scount, pcount, earliest_ms}
"""


async def _load_lua_script(redis: Redis) -> str:
    """
    Load Lua script once and cache SHA
    """
    global _lua_sha
    if _lua_sha is None:
        _lua_sha = await redis.script_load(_LUA)
    return _lua_sha


# -----------------------------------------------------------------------------
# Helpers
# -----------------------------------------------------------------------------

def _period_to_ms(period: str) -> int:
    """
    Convert logical period to milliseconds
    """
    mapping = {
        "second": 1000,
        "minute": 60 * 1000,
        "hour": 60 * 60 * 1000,
        "day": 24 * 60 * 60 * 1000,
        "month": 30 * 24 * 60 * 60 * 1000,  # logical month
    }
    return mapping.get(period, 60 * 1000)


# -----------------------------------------------------------------------------
# Public API
# -----------------------------------------------------------------------------

async def reserve_token(
    org: int,
    channel: str,
    provider: str,
    scope_type: str,
    scope_id: str,
    period_name: str,
    limit: int,
    amount: int = 1,
) -> Tuple[bool, Dict]:
    """
    Attempt to reserve `amount` tokens.

    scope_type:
        - tenant
        - sender
        - campaign
        - provider

    Returns:
        (allowed: bool, info: dict)
    """
    redis = _get_redis()
    sha = await _load_lua_script(redis)

    now_ms = int(time.time() * 1000)
    window_ms = _period_to_ms(period_name)
    member = f"{now_ms}:{uuid.uuid4()}"

    provider_key = (
        f"limit:org:{org}:channel:{channel}:provider:{provider}:period:{period_name}"
    )

    if scope_type == "tenant":
        scope_key = (
            f"limit:org:{org}:channel:{channel}:tenant:period:{period_name}"
        )
    else:
        scope_key = (
            f"limit:org:{org}:channel:{channel}:{scope_type}:{scope_id}:period:{period_name}"
        )

    try:
        res = await redis.evalsha(
            sha,
            2,
            provider_key,
            scope_key,
            now_ms,
            window_ms,
            limit,
            amount,
            member,
        )
    except Exception:
        # Fallback if SCRIPT FLUSH or Redis restart
        res = await redis.eval(
            _LUA,
            2,
            provider_key,
            scope_key,
            now_ms,
            window_ms,
            limit,
            amount,
            member,
        )

    if not res:
        return False, {"error": "no_response"}

    allowed = int(res[0]) == 1

    if allowed:
        return True, {
            "scope_count": int(res[1]),
            "provider_count": int(res[2]),
        }

    earliest_ms = int(res[3]) if len(res) > 3 else 0
    wait_s = (
        max(0.0, (earliest_ms + window_ms - now_ms) / 1000.0)
        if earliest_ms
        else None
    )

    return False, {
        "scope_count": int(res[1]),
        "provider_count": int(res[2]),
        "wait_s": wait_s,
    }


# -----------------------------------------------------------------------------
# Graceful shutdown helper
# -----------------------------------------------------------------------------

async def close_redis():
    global _redis
    if _redis is not None:
        await _redis.close()
        _redis = None
