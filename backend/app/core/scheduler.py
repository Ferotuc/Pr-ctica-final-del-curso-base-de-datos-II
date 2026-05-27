from apscheduler.schedulers.background import BackgroundScheduler

from app.db.session import SessionLocal
from app.services.health_service import run_health_checks


scheduler = BackgroundScheduler(timezone="UTC")


def scheduled_health_check() -> None:
    db = SessionLocal()
    try:
        run_health_checks(db)
    finally:
        db.close()


def start_scheduler(interval_seconds: int) -> None:
    if scheduler.running:
        return
    scheduler.add_job(scheduled_health_check, "interval", seconds=interval_seconds, id="health-check", replace_existing=True)
    scheduler.start()
