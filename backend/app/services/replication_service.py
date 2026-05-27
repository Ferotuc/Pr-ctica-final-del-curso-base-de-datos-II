from sqlalchemy.orm import Session

from app.db.models import AlertLog, ReplicationStatus
from app.services.metrics_service import alerts_counter


def classify_lag(lag_seconds: float) -> str:
    if lag_seconds > 10:
        return "Critical"
    if lag_seconds >= 5:
        return "Warning"
    return "Healthy"


def record_lag(db: Session, db_id: int, scenario: str, lag_seconds: float) -> ReplicationStatus:
    status = classify_lag(lag_seconds)
    row = ReplicationStatus(db_id=db_id, scenario=scenario, lag_seconds=lag_seconds, status=status)
    db.add(row)
    if lag_seconds > 10:
        db.add(AlertLog(db_id=db_id, condition=f"replication_lag > 10 detectado: {lag_seconds}", severity="Warning"))
        alerts_counter.labels(severity="Warning").inc()
    db.commit()
    db.refresh(row)
    return row
