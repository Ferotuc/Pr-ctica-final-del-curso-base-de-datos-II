from sqlalchemy.orm import Session

from app.core.security import encrypt_secret, hash_password
from app.db.models import AlertRule, Connection, User


def seed_database(db: Session) -> None:
    if not db.query(User).filter(User.email == "admin@dataops.com").first():
        db.add(
            User(
                email="admin@dataops.com",
                full_name="Administrador DataOps",
                password_hash=hash_password("Admin123!"),
                role="ADMIN",
            )
        )

    if not db.query(Connection).first():
        db.add(
            Connection(
                name="PostgreSQL Primary",
                engine="PostgreSQL",
                host="postgres",
                port=5432,
                database_name="dataops",
                user_name="dataops",
                encrypted_password=encrypt_secret("dataops"),
                status="ACTIVE",
                health_status="Healthy",
            )
        )

    rules = [
        ("CPU mayor a 85%", "cpu", 85, "Warning", "Correo electronico"),
        ("Deadlocks mayores a 3", "deadlocks", 3, "Critical", "Alerta critica dashboard"),
        ("Backup fallido", "backup_failed", 0, "Critical", "Alarma roja y correo"),
        ("Lag replicacion mayor a 10s", "replication_lag", 10, "Warning", "Notificacion dashboard"),
        ("Disco mayor a 90%", "disk_usage", 90, "Critical", "Correo y alerta visual"),
        ("Conexiones altas", "connections", 80, "Warning", "Notificacion automatica"),
    ]
    for name, metric, threshold, severity, action in rules:
        exists = db.query(AlertRule).filter(AlertRule.metric == metric).first()
        if not exists:
            db.add(AlertRule(name=name, metric=metric, threshold=threshold, severity=severity, action=action))

    db.commit()
