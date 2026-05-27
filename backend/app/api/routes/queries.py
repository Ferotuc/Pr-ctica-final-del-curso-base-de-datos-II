from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models import QueryLog, User
from app.db.session import get_db
from app.schemas import QueryAnalyzeRequest, QueryRead
from app.services.query_analyzer_service import analyze_query, optimize_query

router = APIRouter(prefix="/queries", tags=["Analizador de consultas lentas"])


@router.get("/slow", response_model=list[QueryRead])
def slow_queries(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(QueryLog).filter(QueryLog.classification.in_(["Slow", "Critical"])).order_by(QueryLog.duration_ms.desc()).limit(50).all()


@router.post("/analyze", response_model=QueryRead)
def analyze(payload: QueryAnalyzeRequest, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return analyze_query(db, payload.db_id, payload.query_text, payload.duration_ms, payload.rows_returned)


@router.get("/{query_id}/plan")
def plan(query_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    query = db.get(QueryLog, query_id)
    if not query:
        raise HTTPException(status_code=404, detail="Query no encontrada")
    return {"query_id": query.id, "execution_plan": query.execution_plan}


@router.post("/{query_id}/optimize", response_model=QueryRead)
def optimize(query_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    query = optimize_query(db, query_id)
    if not query:
        raise HTTPException(status_code=404, detail="Query no encontrada")
    return query
