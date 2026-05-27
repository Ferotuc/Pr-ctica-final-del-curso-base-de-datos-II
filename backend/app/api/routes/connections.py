from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models import Connection, User
from app.db.session import get_db
from app.schemas import ConnectionCreate, ConnectionRead, Message
from app.services.connection_service import create_connection, test_connection

router = APIRouter(prefix="/connections", tags=["Motores de base de datos"])


@router.get("", response_model=list[ConnectionRead])
def list_connections(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(Connection).order_by(Connection.id).all()


@router.post("", response_model=ConnectionRead)
def create(payload: ConnectionCreate, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return create_connection(db, payload)


@router.get("/{connection_id}", response_model=ConnectionRead)
def get_one(connection_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    connection = db.get(Connection, connection_id)
    if not connection:
        raise HTTPException(status_code=404, detail="Conexion no encontrada")
    return connection


@router.delete("/{connection_id}", response_model=Message)
def delete(connection_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    connection = db.get(Connection, connection_id)
    if not connection:
        raise HTTPException(status_code=404, detail="Conexion no encontrada")
    db.delete(connection)
    db.commit()
    return Message(message="Conexion eliminada")


@router.post("/{connection_id}/test")
def test(connection_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return test_connection(db, connection_id)
