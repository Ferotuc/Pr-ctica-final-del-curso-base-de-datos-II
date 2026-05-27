from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models import Connection, DbMetric, User
from app.db.session import get_db
from app.schemas import MetricRead
from app.services.health_service import capture_connection_metrics, run_health_checks

router = APIRouter(prefix="/health", tags=["Verificacion de salud"])


@router.get("/summary")
def summary(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    connections = db.query(Connection).all()
    return {
        "total": len(connections),
        "healthy": len([c for c in connections if c.health_status == "Healthy"]),
        "warning": len([c for c in connections if c.health_status == "Warning"]),
        "critical": len([c for c in connections if c.health_status == "Critical"]),
        "connections": connections,
    }


@router.post("/run", response_model=list[MetricRead])
def run(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return run_health_checks(db)


@router.get("/{connection_id}", response_model=list[MetricRead])
def by_connection(connection_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    if not db.get(Connection, connection_id):
        raise HTTPException(status_code=404, detail="Conexion no encontrada")
    return db.query(DbMetric).filter(DbMetric.db_id == connection_id).order_by(DbMetric.capture_time.desc()).limit(100).all()


@router.post("/{connection_id}/capture", response_model=MetricRead)
def capture(connection_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    connection = db.get(Connection, connection_id)
    if not connection:
        raise HTTPException(status_code=404, detail="Conexion no encontrada")
    return capture_connection_metrics(db, connection)
