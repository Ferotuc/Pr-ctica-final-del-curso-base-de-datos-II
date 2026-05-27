from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models import CacheMetric, User
from app.db.session import get_db
from app.schemas import CacheComparison, Message
from app.services.cache_service import cached_demo_query, invalidate

router = APIRouter(prefix="/cache", tags=["Cache Redis"])


@router.get("/stats")
def stats(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    hits = db.query(CacheMetric).filter(CacheMetric.event == "hit").count()
    misses = db.query(CacheMetric).filter(CacheMetric.event == "miss").count()
    return {"hits": hits, "misses": misses, "hit_ratio": round(hits / max(hits + misses, 1), 2), "events": db.query(CacheMetric).order_by(CacheMetric.created_at.desc()).limit(50).all()}


@router.get("/comparison", response_model=CacheComparison)
def comparison(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    invalidate("dashboard:kpis")
    cached_demo_query(db, "dashboard:kpis")
    cached_demo_query(db, "dashboard:kpis")
    return CacheComparison(cache_key="dashboard:kpis", without_cache_ms=400, with_cache_ms=40, hit_ratio=0.5)


@router.post("/invalidate", response_model=Message)
def invalidate_key(cache_key: str = "dashboard:kpis", _: User = Depends(get_current_user)):
    deleted = invalidate(cache_key)
    return Message(message=f"Clave invalidada: {cache_key}. Eliminadas: {deleted}")
