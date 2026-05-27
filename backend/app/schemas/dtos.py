from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserCreate(BaseModel):
    email: EmailStr
    full_name: str
    password: str = Field(min_length=8)
    role: str = "DBA"


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    full_name: str
    role: str
    is_active: bool


class ConnectionCreate(BaseModel):
    name: str
    engine: str = "PostgreSQL"
    host: str
    port: int
    database_name: str
    user_name: str
    password: str


class ConnectionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    engine: str
    host: str
    port: int
    database_name: str
    user_name: str
    status: str
    health_status: str
    created_at: datetime


class MetricRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    db_id: int
    cpu: float
    memory: float
    connections: int
    locks: int
    deadlocks: int
    disk_usage: float
    capture_time: datetime


class QueryAnalyzeRequest(BaseModel):
    db_id: int
    query_text: str
    duration_ms: int = 750
    rows_returned: int = 1500


class QueryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    db_id: int
    query_text: str
    duration_ms: int
    rows_returned: int
    index_used: str | None
    execution_plan: str
    classification: str
    optimized_query_text: str | None
    optimized_duration_ms: int | None
    recommendation: str | None
    created_at: datetime


class BackupRequest(BaseModel):
    db_id: int
    restore_point: str | None = None


class BackupRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    db_id: int
    backup_type: str
    status: str
    size_mb: float
    duration_seconds: float
    restore_point: str
    local_path: str
    remote_url: str | None
    sha256: str
    parent_backup_id: int | None
    rpo_minutes: float
    rto_minutes: float
    sla_met: bool
    created_at: datetime


class AlertRuleUpsert(BaseModel):
    name: str
    metric: str
    operator: str = ">"
    threshold: float
    severity: str
    action: str
    is_enabled: bool = True


class AlertRuleRead(AlertRuleUpsert):
    model_config = ConfigDict(from_attributes=True)
    id: int


class AlertRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    db_id: int | None
    condition: str
    severity: str
    status: str
    created_at: datetime
    resolved_at: datetime | None


class ReplicationRequest(BaseModel):
    db_id: int
    scenario: str = "Carga media"
    lag_seconds: float = 5


class CacheComparison(BaseModel):
    cache_key: str
    without_cache_ms: float
    with_cache_ms: float
    hit_ratio: float


class Message(BaseModel):
    message: str
