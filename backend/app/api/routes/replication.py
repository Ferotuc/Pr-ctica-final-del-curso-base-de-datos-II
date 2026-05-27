from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models import ReplicationStatus, User
from app.db.session import get_db
from app.schemas import ReplicationRequest
from app.services.replication_service import record_lag

router = APIRouter(prefix="/replication", tags=["Replicacion"])


@router.get("/status")
def status(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(ReplicationStatus).order_by(ReplicationStatus.captured_at.desc()).limit(100).all()


@router.post("/simulate-lag")
def simulate_lag(payload: ReplicationRequest, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return record_lag(db, payload.db_id, payload.scenario, payload.lag_seconds)
