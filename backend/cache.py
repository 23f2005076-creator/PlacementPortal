"""
Redis Cache Utilities - Falls back to in-memory when Redis unavailable
"""
import json
from functools import wraps

# Lazy init - try Redis, fallback to in-memory
_redis_client = None
_memory_cache = {}

def _get_redis():
    global _redis_client
    if _redis_client is False:
        return None
    if _redis_client is not None:
        return _redis_client
    try:
        import redis
        from backend.config import Config
        _redis_client = redis.from_url(Config.REDIS_URL, decode_responses=True)
        _redis_client.ping()
        return _redis_client
    except Exception:
        _redis_client = False
        return None

def cache_key(prefix, *args, **kwargs):
    """Generate cache key"""
    key_parts = [prefix]
    key_parts.extend([str(arg) for arg in args])
    key_parts.extend([f"{k}:{v}" for k, v in sorted(kwargs.items())])
    return ":".join(key_parts)

def get_cache(key):
    """Get value from cache"""
    try:
        r = _get_redis()
        if r:
            value = r.get(key)
            if value:
                return json.loads(value)
        else:
            if key in _memory_cache:
                return _memory_cache[key][0]
    except Exception as e:
        if key in _memory_cache:
            return _memory_cache[key][0]
    return None

def set_cache(key, value, timeout=300):
    """Set value in cache"""
    try:
        r = _get_redis()
        if r:
            r.setex(key, timeout, json.dumps(value))
        else:
            _memory_cache[key] = (value, timeout)
    except Exception as e:
        _memory_cache[key] = (value, timeout)

def delete_cache(key):
    """Delete key from cache"""
    try:
        r = _get_redis()
        if r:
            r.delete(key)
        elif key in _memory_cache:
            del _memory_cache[key]
    except Exception:
        if key in _memory_cache:
            del _memory_cache[key]

def clear_pattern(pattern):
    """Clear all keys matching pattern"""
    try:
        r = _get_redis()
        if r:
            keys = r.keys(pattern)
            if keys:
                r.delete(*keys)
        else:
            import fnmatch
            to_del = [k for k in _memory_cache if fnmatch.fnmatch(k, pattern)]
            for k in to_del:
                del _memory_cache[k]
    except Exception:
        pass

def cached(timeout=300):
    """Decorator to cache function results"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Generate cache key from function name and arguments
            key = cache_key(f.__name__, *args, **kwargs)
            
            # Try to get from cache
            cached_value = get_cache(key)
            if cached_value is not None:
                return cached_value
            
            # Execute function and cache result
            result = f(*args, **kwargs)
            set_cache(key, result, timeout)
            return result
        return decorated_function
    return decorator
