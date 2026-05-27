from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(180), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(180))
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(30), default="ADMIN")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Connection(Base):
    __tablename__ = "connections"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), index=True)
    engine: Mapped[str] = mapped_column(String(40), default="PostgreSQL")
    host: Mapped[str] = mapped_column(String(180))
    port: Mapped[int] = mapped_column(Integer)
    database_name: Mapped[str] = mapped_column(String(120))
    user_name: Mapped[str] = mapped_column(String(120))
    encrypted_password: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(30), default="INACTIVE")
    health_status: Mapped[str] = mapped_column(String(30), default="Warning")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    metrics = relationship("DbMetric", back_populates="connection", cascade="all, delete-orphan")


class DbMetric(Base):
    __tablename__ = "db_metrics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    db_id: Mapped[int] = mapped_column(ForeignKey("connections.id"))
    cpu: Mapped[float] = mapped_column(Float)
    memory: Mapped[float] = mapped_column(Float)
    connections: Mapped[int] = mapped_column(Integer)
    locks: Mapped[int] = mapped_column(Integer)
    deadlocks: Mapped[int] = mapped_column(Integer)
    disk_usage: Mapped[float] = mapped_column(Float)
    capture_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    connection = relationship("Connection", back_populates="metrics")


class QueryLog(Base):
    __tablename__ = "query_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    db_id: Mapped[int] = mapped_column(ForeignKey("connections.id"))
    query_text: Mapped[str] = mapped_column(Text)
    duration_ms: Mapped[int] = mapped_column(Integer)
    rows_returned: Mapped[int] = mapped_column(Integer)
    index_used: Mapped[str | None] = mapped_column(String(180), nullable=True)
    execution_plan: Mapped[str] = mapped_column(Text)
    classification: Mapped[str] = mapped_column(String(30))
    optimized_query_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    optimized_duration_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    recommendation: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class TxLog(Base):
    __tablename__ = "tx_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    db_id: Mapped[int] = mapped_column(ForeignKey("connections.id"))
    session: Mapped[str] = mapped_column(String(80))
    operation: Mapped[str] = mapped_column(String(20))
    started_at: Mapped[datetime] = mapped_column(DateTime)
    finished_at: Mapped[datetime] = mapped_column(DateTime)
    wait_time: Mapped[int] = mapped_column(Integer)
    lock_type: Mapped[str] = mapped_column(String(30))
    resolution: Mapped[str | None] = mapped_column(Text, nullable=True)


class BackupHistory(Base):
    __tablename__ = "backup_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    db_id: Mapped[int] = mapped_column(ForeignKey("connections.id"))
    backup_type: Mapped[str] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(30), default="SUCCESS")
    size_mb: Mapped[float] = mapped_column(Float)
    duration_seconds: Mapped[float] = mapped_column(Float)
    restore_point: Mapped[str] = mapped_column(String(120))
    local_path: Mapped[str] = mapped_column(Text)
    remote_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    sha256: Mapped[str] = mapped_column(String(128))
    parent_backup_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    rpo_minutes: Mapped[float] = mapped_column(Float, default=15)
    rto_minutes: Mapped[float] = mapped_column(Float, default=45)
    sla_met: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class RestoreHistory(Base):
    __tablename__ = "restore_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    backup_id: Mapped[int] = mapped_column(ForeignKey("backup_history.id"))
    status: Mapped[str] = mapped_column(String(30))
    rpo_minutes: Mapped[float] = mapped_column(Float)
    rto_minutes: Mapped[float] = mapped_column(Float)
    notes: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ReplicationStatus(Base):
    __tablename__ = "replication_status"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    db_id: Mapped[int] = mapped_column(ForeignKey("connections.id"))
    scenario: Mapped[str] = mapped_column(String(80))
    lag_seconds: Mapped[float] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String(30))
    captured_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class CacheMetric(Base):
    __tablename__ = "cache_metrics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    cache_key: Mapped[str] = mapped_column(String(240))
    event: Mapped[str] = mapped_column(String(20))
    response_ms: Mapped[float] = mapped_column(Float)
    ttl_seconds: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class AlertRule(Base):
    __tablename__ = "alert_rules"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    metric: Mapped[str] = mapped_column(String(80))
    operator: Mapped[str] = mapped_column(String(10), default=">")
    threshold: Mapped[float] = mapped_column(Float)
    severity: Mapped[str] = mapped_column(String(30))
    action: Mapped[str] = mapped_column(String(120))
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=True)


class AlertLog(Base):
    __tablename__ = "alert_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    rule_id: Mapped[int | None] = mapped_column(ForeignKey("alert_rules.id"), nullable=True)
    db_id: Mapped[int | None] = mapped_column(ForeignKey("connections.id"), nullable=True)
    condition: Mapped[str] = mapped_column(Text)
    severity: Mapped[str] = mapped_column(String(30))
    status: Mapped[str] = mapped_column(String(30), default="OPEN")
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class AuditLog(Base):
    __tablename__ = "audit_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    action: Mapped[str] = mapped_column(String(120))
    detail: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class SystemSetting(Base):
    __tablename__ = "system_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    key: Mapped[str] = mapped_column(String(120), unique=True)
    value: Mapped[str] = mapped_column(Text)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
