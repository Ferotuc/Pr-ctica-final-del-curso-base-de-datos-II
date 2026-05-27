from sqlalchemy.orm import Session

from app.db.models import Connection, DbMetric
from app.services.alert_service import evaluate_metric_alerts
from app.services.connection_service import get_connector
from app.services.metrics_service import publish_db_metrics


def classify_health(metrics: dict) -> str:
    if metrics["cpu"] > 85 or metrics["disk_usage"] > 90 or metrics["deadlocks"] > 3:
        return "Critical"
    if metrics["cpu"] > 70 or metrics["memory"] > 80 or metrics["connections"] > 80 or metrics["locks"] > 8:
        return "Warning"
    return "Healthy"


def capture_connection_metrics(db: Session, connection: Connection) -> DbMetric:
    metrics = get_connector(connection).collect_metrics()
    health = classify_health(metrics)
    connection.health_status = health
    connection.status = "ACTIVE"
    row = DbMetric(db_id=connection.id, **metrics)
    db.add(row)
    db.commit()
    db.refresh(row)
    publish_db_metrics(connection.name, metrics["cpu"], metrics["memory"], metrics["locks"], metrics["deadlocks"], metrics["disk_usage"])
    evaluate_metric_alerts(db, connection.id, metrics)
    return row


def run_health_checks(db: Session) -> list[DbMetric]:
    rows: list[DbMetric] = []
    for connection in db.query(Connection).all():
        try:
            rows.append(capture_connection_metrics(db, connection))
        except Exception:
            connection.status = "ERROR"
            connection.health_status = "Critical"
            db.commit()
    return rows
