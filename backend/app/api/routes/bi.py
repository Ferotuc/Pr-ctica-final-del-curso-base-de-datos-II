from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models import User
from app.db.session import get_db
from app.services import bi_service

router = APIRouter(prefix="/bi", tags=["Inteligencia de negocio"])


@router.get("/kpis")
def kpis(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return bi_service.kpis(db)


@router.get("/top-queries")
def top_queries(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return bi_service.top_queries(db)


@router.get("/sla")
def sla(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return bi_service.backup_sla(db)


@router.get("/availability")
def availability(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return bi_service.kpis(db)


@router.get("/replication")
def replication(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return bi_service.replication(db)


@router.get("/powerbi-dataset")
def powerbi_dataset(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return bi_service.powerbi_dataset(db)
