from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models import TxLog, User
from app.db.session import get_db
from app.services.concurrency_service import simulate_concurrency

router = APIRouter(prefix="/concurrency", tags=["Concurrencia"])


@router.post("/simulate")
def simulate(db_id: int = 1, users: int = 100, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return simulate_concurrency(db, db_id, users)


@router.get("/logs")
def logs(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(TxLog).order_by(TxLog.started_at.desc()).limit(200).all()


@router.get("/deadlocks")
def deadlocks(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(TxLog).filter(TxLog.lock_type == "DEADLOCK").order_by(TxLog.started_at.desc()).limit(100).all()
