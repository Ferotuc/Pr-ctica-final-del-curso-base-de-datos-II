import random

import pymssql

from app.connectors.base import ConnectionProbe, DatabaseConnector


class SqlServerConnector(DatabaseConnector):
    def __init__(self, host: str, port: int, database: str, user: str, password: str):
        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.password = password

    def test_connection(self) -> ConnectionProbe:
        try:
            with pymssql.connect(
                server=self.host,
                port=str(self.port),
                user=self.user,
                password=self.password,
                database=self.database,
                login_timeout=5,
                timeout=5,
            ):
                return ConnectionProbe(ok=True, message="Conexion SQL Server exitosa")
        except Exception as exc:  # pragma: no cover - depends on external DB
            return ConnectionProbe(ok=False, message=str(exc))

    def collect_metrics(self) -> dict:
        metrics = {
            "cpu": round(random.uniform(18, 90), 2),
            "memory": round(random.uniform(30, 86), 2),
            "connections": random.randint(5, 90),
            "locks": random.randint(0, 10),
            "deadlocks": random.choice([0, 0, 1, 2, 4]),
            "disk_usage": round(random.uniform(35, 94), 2),
        }
        try:
            with pymssql.connect(
                server=self.host,
                port=str(self.port),
                user=self.user,
                password=self.password,
                database=self.database,
                login_timeout=5,
                timeout=5,
            ) as connection:
                with connection.cursor() as cursor:
                    cursor.execute("select count(*) from sys.dm_exec_sessions")
                    metrics["connections"] = int(cursor.fetchone()[0])
                    cursor.execute("select count(*) from sys.dm_tran_locks")
                    metrics["locks"] = int(cursor.fetchone()[0])
        except Exception:
            # SQL Server Express may deny DMV permissions; fallback metrics keep the demo alive.
            pass
        return metrics
