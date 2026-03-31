"""
In-memory TTL cache service using cachetools.
"""
from cachetools import TTLCache
from app.config import CACHE_TTL_SECONDS, CACHE_MAX_SIZE
import functools
import hashlib
import json

# Global cache instance
_cache = TTLCache(maxsize=CACHE_MAX_SIZE, ttl=CACHE_TTL_SECONDS)


def make_cache_key(*args, **kwargs) -> str:
    """Create a deterministic cache key from args and kwargs."""
    raw = json.dumps({"args": [str(a) for a in args], "kwargs": {str(k): str(v) for k, v in kwargs.items()}}, sort_keys=True)
    return hashlib.md5(raw.encode()).hexdigest()


def cached(func):
    """
    Decorator that caches function results with TTL.
    Skips the first arg if it's a DB session (not serializable).
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        # Build key from function name + relevant args (skip db session)
        cache_args = args[1:] if args else args
        key = f"{func.__name__}:{make_cache_key(*cache_args, **kwargs)}"

        if key in _cache:
            return _cache[key]

        result = func(*args, **kwargs)
        _cache[key] = result
        return result

    return wrapper


def clear_cache():
    """Clear the entire cache."""
    _cache.clear()
