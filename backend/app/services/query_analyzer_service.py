import json

from sqlalchemy.orm import Session

from app.db.models import QueryLog
from app.services.metrics_service import query_duration_histogram


def classify_query(duration_ms: int) -> str:
    if duration_ms < 100:
        return "Fast"
    if duration_ms <= 500:
        return "Medium"
    if duration_ms <= 2000:
        return "Slow"
    return "Critical"


def analyze_query(db: Session, db_id: int, query_text: str, duration_ms: int, rows_returned: int) -> QueryLog:
    classification = classify_query(duration_ms)
    recommendation = "Crear indice compuesto sobre columnas de filtro y revisar SELECT *." if classification in {"Slow", "Critical"} else "Consulta aceptable."
    plan = {
        "node": "Seq Scan" if classification in {"Slow", "Critical"} else "Index Scan",
        "cost": round(duration_ms / 10, 2),
        "rows": rows_returned,
        "recommendation": recommendation,
    }
    row = QueryLog(
        db_id=db_id,
        query_text=query_text,
        duration_ms=duration_ms,
        rows_returned=rows_returned,
        index_used=None if classification in {"Slow", "Critical"} else "idx_demo_lookup",
        execution_plan=json.dumps(plan),
        classification=classification,
        recommendation=recommendation,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    query_duration_histogram.observe(duration_ms)
    return row


def optimize_query(db: Session, query_id: int) -> QueryLog | None:
    query = db.get(QueryLog, query_id)
    if not query:
        return None
    query.optimized_query_text = query.query_text.replace("SELECT *", "SELECT id, name, status")
    query.optimized_duration_ms = max(25, int(query.duration_ms * 0.22))
    query.index_used = "idx_dataops_optimized_filter"
    query.recommendation = "Indice sugerido aplicado en demo: idx_dataops_optimized_filter."
    db.commit()
    db.refresh(query)
    return query
