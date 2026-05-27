from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models import AlertLog, AlertRule, User
from app.db.session import get_db
from app.schemas import AlertRead, AlertRuleRead, AlertRuleUpsert
from app.services.alert_service import resolve_alert, send_alert_email

router = APIRouter(prefix="/alerts", tags=["Motor de alertas"])


@router.get("", response_model=list[AlertRead])
def list_alerts(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(AlertLog).order_by(AlertLog.created_at.desc()).limit(100).all()


@router.post("/{alert_id}/resolve", response_model=AlertRead)
def resolve(alert_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    alert = resolve_alert(db, alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alerta no encontrada")
    return alert


@router.get("/rules", response_model=list[AlertRuleRead])
def rules(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(AlertRule).order_by(AlertRule.id).all()


@router.post("/rules", response_model=AlertRuleRead)
def create_rule(payload: AlertRuleUpsert, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    rule = AlertRule(**payload.model_dump())
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return rule


@router.put("/rules/{rule_id}", response_model=AlertRuleRead)
def update_rule(rule_id: int, payload: AlertRuleUpsert, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    rule = db.get(AlertRule, rule_id)
    if not rule:
        raise HTTPException(status_code=404, detail="Regla no encontrada")
    for key, value in payload.model_dump().items():
        setattr(rule, key, value)
    db.commit()
    db.refresh(rule)
    return rule


@router.post("/test-email")
def test_email(_: User = Depends(get_current_user)):
    return send_alert_email(
        "Prueba DataOps Control Center",
        "Correo de prueba del motor de alertas. Si recibes este mensaje, SMTP esta configurado correctamente.",
    )
