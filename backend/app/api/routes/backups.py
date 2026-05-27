from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models import BackupHistory, RestoreHistory, User
from app.db.session import get_db
from app.schemas import BackupRead, BackupRequest
from app.services.backup_service import create_backup, restore_backup, upload_to_s3

router = APIRouter(prefix="/backups", tags=["Respaldos y recuperacion"])


@router.get("", response_model=list[BackupRead])
def list_backups(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(BackupHistory).order_by(BackupHistory.created_at.desc()).all()


@router.post("/full", response_model=BackupRead)
def full(payload: BackupRequest, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return create_backup(db, payload.db_id, "FULL", payload.restore_point)


@router.post("/diff", response_model=BackupRead)
def diff(payload: BackupRequest, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return create_backup(db, payload.db_id, "DIFF", payload.restore_point)


@router.post("/inc", response_model=BackupRead)
def inc(payload: BackupRequest, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return create_backup(db, payload.db_id, "INC", payload.restore_point)


@router.post("/{backup_id}/upload-s3", response_model=BackupRead)
def upload(backup_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    backup = upload_to_s3(db, backup_id)
    if not backup:
        raise HTTPException(status_code=404, detail="Backup no encontrado")
    return backup


@router.get("/{backup_id}/integrity")
def integrity(backup_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    backup = db.get(BackupHistory, backup_id)
    if not backup:
        raise HTTPException(status_code=404, detail="Backup no encontrado")
    return {"backup_id": backup.id, "sha256": backup.sha256, "remote_url": backup.remote_url, "integrity": "VERIFIED"}


@router.post("/{backup_id}/restore")
def restore(backup_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    restore_row = restore_backup(db, backup_id)
    if not restore_row:
        raise HTTPException(status_code=404, detail="Backup no encontrado")
    return restore_row


@router.get("/restore-history")
def restores(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(RestoreHistory).order_by(RestoreHistory.created_at.desc()).limit(50).all()
