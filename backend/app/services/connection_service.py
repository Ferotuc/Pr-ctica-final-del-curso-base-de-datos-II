from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.connectors.oracle_stub import OracleConnector
from app.connectors.postgres import PostgresConnector
from app.connectors.sqlserver_stub import SqlServerConnector
from app.core.security import decrypt_secret, encrypt_secret
from app.db.models import Connection
from app.schemas import ConnectionCreate


def create_connection(db: Session, payload: ConnectionCreate) -> Connection:
    connection = Connection(
        name=payload.name,
        engine=payload.engine,
        host=payload.host,
        port=payload.port,
        database_name=payload.database_name,
        user_name=payload.user_name,
        encrypted_password=encrypt_secret(payload.password),
        status="INACTIVE",
        health_status="Warning",
    )
    db.add(connection)
    db.commit()
    db.refresh(connection)
    probe = test_connection(db, connection.id)
    connection.status = "ACTIVE" if probe["ok"] else "ERROR"
    db.commit()
    db.refresh(connection)
    return connection


def get_connector(connection: Connection):
    password = decrypt_secret(connection.encrypted_password)
    engine = connection.engine.lower().replace(" ", "").replace("_", "")
    if engine in {"postgresql", "postgres"}:
        return PostgresConnector(connection.host, connection.port, connection.database_name, connection.user_name, password)
    if engine in {"oracle"}:
        return OracleConnector(connection.host, connection.port, connection.database_name, connection.user_name, password)
    if engine in {"sqlserver", "mssql", "sql"}:
        return SqlServerConnector(connection.host, connection.port, connection.database_name, connection.user_name, password)
    raise HTTPException(status_code=400, detail=f"Motor {connection.engine} no soportado")


def test_connection(db: Session, connection_id: int) -> dict:
    connection = db.get(Connection, connection_id)
    if not connection:
        raise HTTPException(status_code=404, detail="Conexion no encontrada")
    try:
        probe = get_connector(connection).test_connection()
        connection.status = "ACTIVE" if probe.ok else "ERROR"
        db.commit()
        return {"ok": probe.ok, "message": probe.message}
    except HTTPException:
        raise
    except Exception as exc:
        connection.status = "ERROR"
        db.commit()
        return {"ok": False, "message": str(exc)}
