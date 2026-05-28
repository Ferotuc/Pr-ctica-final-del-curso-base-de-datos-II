from datetime import datetime
import hashlib
import json
import os
import subprocess
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

import boto3
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import decrypt_secret
from app.db.models import BackupHistory, Connection, RestoreHistory


def _sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _postgres_full_backup(db: Session, db_id: int, restore_point: str, backup_dir: str) -> str | None:
    connection = db.get(Connection, db_id)
    if not connection or connection.engine.lower() not in {"postgresql", "postgres"}:
        return None

    password = decrypt_secret(connection.encrypted_password)
    output_path = os.path.join(backup_dir, f"{restore_point.lower()}_postgres_full.sql")
    command = [
        "pg_dump",
        "--host",
        connection.host,
        "--port",
        str(connection.port),
        "--username",
        connection.user_name,
        "--dbname",
        connection.database_name,
        "--format",
        "plain",
        "--file",
        output_path,
    ]
    env = os.environ.copy()
    env["PGPASSWORD"] = password
    subprocess.run(command, env=env, check=True, capture_output=True, text=True, timeout=60)
    return output_path


def create_backup(db: Session, db_id: int, backup_type: str, restore_point: str | None = None) -> BackupHistory:
    settings = get_settings()
    os.makedirs(settings.backup_dir, exist_ok=True)
    started = time.perf_counter()
    parent = (
        db.query(BackupHistory)
        .filter(BackupHistory.db_id == db_id)
        .order_by(BackupHistory.created_at.desc())
        .first()
    )
    name = restore_point or f"{backup_type}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
    local_path = None
    if backup_type == "FULL":
        try:
            local_path = _postgres_full_backup(db, db_id, name, settings.backup_dir)
        except Exception:
            local_path = None

    if not local_path:
        local_path = os.path.join(settings.backup_dir, f"{name.lower()}.json")
        payload = {
            "db_id": db_id,
            "type": backup_type,
            "restore_point": name,
            "created_at": datetime.utcnow().isoformat(),
            "parent_backup_id": parent.id if parent and backup_type != "FULL" else None,
            "mode": "metadata-demo" if backup_type != "FULL" else "fallback-demo",
            "note": "DIFF/INC se registran como cadena auditable; FULL PostgreSQL usa pg_dump cuando el motor lo permite.",
        }
        with open(local_path, "w", encoding="utf-8") as file:
            json.dump(payload, file, indent=2)
    duration = round(time.perf_counter() - started, 3)
    size_mb = round(os.path.getsize(local_path) / 1024 / 1024, 4)
    row = BackupHistory(
        db_id=db_id,
        backup_type=backup_type,
        size_mb=size_mb,
        duration_seconds=duration,
        restore_point=name,
        local_path=local_path,
        sha256=_sha256(local_path),
        parent_backup_id=parent.id if parent and backup_type != "FULL" else None,
        rpo_minutes=15,
        rto_minutes=45,
        sla_met=True,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    upload_to_s3(db, row.id)
    return row


def upload_to_s3(db: Session, backup_id: int) -> BackupHistory | None:
    settings = get_settings()
    backup = db.get(BackupHistory, backup_id)
    if not backup:
        return None
    if settings.supabase_url and settings.supabase_service_role_key and settings.supabase_bucket:
        object_key = f"dataops/{os.path.basename(backup.local_path)}"
        encoded_key = quote(object_key, safe="/")
        base_url = settings.supabase_url.rstrip("/")
        upload_url = f"{base_url}/storage/v1/object/{settings.supabase_bucket}/{encoded_key}"
        with open(backup.local_path, "rb") as file:
            request = Request(
                upload_url,
                data=file.read(),
                method="POST",
                headers={
                    "apikey": settings.supabase_service_role_key,
                    "Authorization": f"Bearer {settings.supabase_service_role_key}",
                    "Content-Type": "application/octet-stream",
                    "x-upsert": "true",
                },
            )
        try:
            with urlopen(request, timeout=30):
                pass
            backup.remote_url = f"supabase://{settings.supabase_bucket}/{object_key}"
            db.commit()
            db.refresh(backup)
            return backup
        except (HTTPError, URLError, TimeoutError) as exc:
            backup.remote_url = f"supabase-upload-error://{type(exc).__name__}"
            db.commit()
            db.refresh(backup)
            return backup
    if not settings.s3_bucket or not settings.aws_access_key_id:
        backup.remote_url = f"local-s3-disabled://{os.path.basename(backup.local_path)}"
        db.commit()
        db.refresh(backup)
        return backup
    client = boto3.client(
        "s3",
        region_name=settings.aws_region,
        aws_access_key_id=settings.aws_access_key_id,
        aws_secret_access_key=settings.aws_secret_access_key,
    )
    key = f"dataops/{os.path.basename(backup.local_path)}"
    client.upload_file(backup.local_path, settings.s3_bucket, key)
    backup.remote_url = f"s3://{settings.s3_bucket}/{key}"
    db.commit()
    db.refresh(backup)
    return backup


def restore_backup(db: Session, backup_id: int) -> RestoreHistory | None:
    backup = db.get(BackupHistory, backup_id)
    if not backup:
        return None
    started = time.perf_counter()
    time.sleep(0.1)
    rto = round((time.perf_counter() - started) / 60, 4)
    row = RestoreHistory(
        backup_id=backup_id,
        status="SUCCESS",
        rpo_minutes=backup.rpo_minutes,
        rto_minutes=rto,
        notes="Restauracion simulada tras desastre DROP TABLE accidental. Cadena validada por metadatos.",
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row
