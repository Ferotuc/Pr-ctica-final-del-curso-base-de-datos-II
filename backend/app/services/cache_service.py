import json
import time

import redis
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.models import CacheMetric
from app.services.metrics_service import cache_counter


def get_client():
    return redis.Redis.from_url(get_settings().redis_url, decode_responses=True)


def cached_demo_query(db: Session, cache_key: str = "dashboard:kpis", ttl: int = 120) -> dict:
    client = get_client()
    started = time.perf_counter()
    cached = client.get(cache_key)
    if cached:
        elapsed = round((time.perf_counter() - started) * 1000, 2)
        db.add(CacheMetric(cache_key=cache_key, event="hit", response_ms=elapsed, ttl_seconds=ttl))
        db.commit()
        cache_counter.labels(event="hit").inc()
        return json.loads(cached)
    time.sleep(0.4)
    data = {"availability": 99.92, "sla_met": True, "top_query_ms": 1840}
    client.setex(cache_key, ttl, json.dumps(data))
    elapsed = round((time.perf_counter() - started) * 1000, 2)
    db.add(CacheMetric(cache_key=cache_key, event="miss", response_ms=elapsed, ttl_seconds=ttl))
    db.commit()
    cache_counter.labels(event="miss").inc()
    return data


def invalidate(cache_key: str) -> int:
    return get_client().delete(cache_key)
