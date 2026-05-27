from datetime import datetime, timedelta
import random

from sqlalchemy.orm import Session

from app.db.models import TxLog


OPERATIONS = ["INSERT", "UPDATE", "DELETE", "SELECT"]


def simulate_concurrency(db: Session, db_id: int, users: int = 100) -> dict:
    deadlocks = 0
    rows: list[TxLog] = []
    now = datetime.utcnow()
    for index in range(users):
        wait = random.randint(5, 1800)
        lock_type = random.choices(
            ["SHARED", "EXCLUSIVE", "DEADLOCK", "TIMEOUT"],
            weights=[55, 30, 8, 7],
            k=1,
        )[0]
        if lock_type == "DEADLOCK":
            deadlocks += 1
        started = now + timedelta(milliseconds=index * 10)
        rows.append(
            TxLog(
                db_id=db_id,
                session=f"session-{index + 1:03d}",
                operation=random.choice(OPERATIONS),
                started_at=started,
                finished_at=started + timedelta(milliseconds=wait),
                wait_time=wait,
                lock_type=lock_type,
                resolution="Victima de deadlock terminada y transaccion reintentada" if lock_type == "DEADLOCK" else None,
            )
        )
    db.add_all(rows)
    db.commit()
    return {"users": users, "transactions": len(rows), "deadlocks_detected": deadlocks, "resolution": "Deadlocks resueltos por rollback controlado y retry"}
