from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db.models import AlertLog, BackupHistory, CacheMetric, Connection, DbMetric, QueryLog, ReplicationStatus, TxLog


def kpis(db: Session) -> dict:
    total = db.query(Connection).count()
    healthy = db.query(Connection).filter(Connection.health_status == "Healthy").count()
    availability = round((healthy / total) * 100, 2) if total else 100
    avg_cpu = db.query(func.avg(DbMetric.cpu)).scalar() or 0
    hit_count = db.query(CacheMetric).filter(CacheMetric.event == "hit").count()
    miss_count = db.query(CacheMetric).filter(CacheMetric.event == "miss").count()
    hit_ratio = round(hit_count / max(hit_count + miss_count, 1), 2)
    return {
        "availability_percent": availability,
        "target_availability": 99.9,
        "average_cpu": round(float(avg_cpu), 2),
        "cache_hit_ratio": hit_ratio,
        "backup_sla_met": db.query(BackupHistory).filter(BackupHistory.sla_met.is_(False)).count() == 0,
    }


def top_queries(db: Session) -> list[dict]:
    rows = db.query(QueryLog).order_by(QueryLog.duration_ms.desc()).limit(10).all()
    return [
        {
            "id": row.id,
            "duration_ms": row.duration_ms,
            "classification": row.classification,
            "query_text": row.query_text,
            "optimized_duration_ms": row.optimized_duration_ms,
        }
        for row in rows
    ]


def backup_sla(db: Session) -> list[dict]:
    return [
        {
            "id": row.id,
            "type": row.backup_type,
            "status": row.status,
            "rpo_minutes": row.rpo_minutes,
            "rto_minutes": row.rto_minutes,
            "sla_met": row.sla_met,
            "created_at": row.created_at,
        }
        for row in db.query(BackupHistory).order_by(BackupHistory.created_at.desc()).limit(30).all()
    ]


def replication(db: Session) -> list[dict]:
    return [
        {"scenario": row.scenario, "lag_seconds": row.lag_seconds, "status": row.status, "captured_at": row.captured_at}
        for row in db.query(ReplicationStatus).order_by(ReplicationStatus.captured_at.desc()).limit(30).all()
    ]


def powerbi_dataset(db: Session) -> dict:
    return {
        "kpis": kpis(db),
        "connections": [
            {"id": row.id, "name": row.name, "engine": row.engine, "status": row.status, "health_status": row.health_status}
            for row in db.query(Connection).order_by(Connection.id).all()
        ],
        "metrics": [
            {
                "db_id": row.db_id,
                "cpu": row.cpu,
                "memory": row.memory,
                "connections": row.connections,
                "locks": row.locks,
                "deadlocks": row.deadlocks,
                "disk_usage": row.disk_usage,
                "capture_time": row.capture_time,
            }
            for row in db.query(DbMetric).order_by(DbMetric.capture_time.desc()).limit(500).all()
        ],
        "top_queries": top_queries(db),
        "transactions": [
            {"operation": row.operation, "wait_time": row.wait_time, "lock_type": row.lock_type, "started_at": row.started_at}
            for row in db.query(TxLog).order_by(TxLog.started_at.desc()).limit(500).all()
        ],
        "backups": backup_sla(db),
        "replication": replication(db),
        "alerts": [
            {"condition": row.condition, "severity": row.severity, "status": row.status, "created_at": row.created_at}
            for row in db.query(AlertLog).order_by(AlertLog.created_at.desc()).limit(200).all()
        ],
    }
