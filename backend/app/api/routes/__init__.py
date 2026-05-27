from fastapi import APIRouter

from app.api.routes import alerts, auth, backups, bi, cache, concurrency, connections, health, queries, replication

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(connections.router)
api_router.include_router(health.router)
api_router.include_router(queries.router)
api_router.include_router(concurrency.router)
api_router.include_router(backups.router)
api_router.include_router(replication.router)
api_router.include_router(cache.router)
api_router.include_router(alerts.router)
api_router.include_router(bi.router)
