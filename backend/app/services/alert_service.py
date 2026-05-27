from datetime import datetime
from email.message import EmailMessage
import smtplib

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.models import AlertLog, AlertRule
from app.services.metrics_service import alerts_counter


def send_alert_email(subject: str, body: str) -> dict:
    settings = get_settings()
    if not settings.smtp_host or not settings.alert_email_to:
        return {"sent": False, "reason": "SMTP no configurado"}

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = settings.smtp_from
    message["To"] = settings.alert_email_to
    message.set_content(body)

    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as server:
        if settings.smtp_use_tls:
            server.starttls()
        if settings.smtp_user:
            server.login(settings.smtp_user, settings.smtp_password)
        server.send_message(message)
    return {"sent": True, "to": settings.alert_email_to}


def evaluate_metric_alerts(db: Session, db_id: int, metrics: dict) -> list[AlertLog]:
    generated: list[AlertLog] = []
    rules = db.query(AlertRule).filter(AlertRule.is_enabled.is_(True)).all()
    for rule in rules:
        if rule.metric not in metrics:
            continue
        value = float(metrics[rule.metric])
        triggered = value > rule.threshold if rule.operator == ">" else value < rule.threshold
        if triggered:
            alert = AlertLog(
                rule_id=rule.id,
                db_id=db_id,
                condition=f"{rule.metric} {rule.operator} {rule.threshold} detectado: {value}",
                severity=rule.severity,
            )
            db.add(alert)
            alerts_counter.labels(severity=rule.severity).inc()
            generated.append(alert)
            if "correo" in rule.action.lower():
                try:
                    send_alert_email(
                        f"DataOps {rule.severity}: {rule.name}",
                        f"Condicion: {alert.condition}\nMotor ID: {db_id}\nAccion: {rule.action}",
                    )
                except Exception:
                    pass
    db.commit()
    return generated


def resolve_alert(db: Session, alert_id: int) -> AlertLog | None:
    alert = db.get(AlertLog, alert_id)
    if alert:
        alert.status = "RESOLVED"
        alert.resolved_at = datetime.utcnow()
        db.commit()
        db.refresh(alert)
    return alert
