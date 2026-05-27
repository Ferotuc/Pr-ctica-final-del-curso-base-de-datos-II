import random

import oracledb

from app.connectors.base import ConnectionProbe, DatabaseConnector


class OracleConnector(DatabaseConnector):
    def __init__(self, host: str, port: int, service_name: str, user: str, password: str):
        self.host = host
        self.port = port
        self.service_name = service_name
        self.user = user
        self.password = password

    def _dsn(self) -> str:
        return oracledb.makedsn(self.host, self.port, service_name=self.service_name)

    def test_connection(self) -> ConnectionProbe:
        try:
            with oracledb.connect(user=self.user, password=self.password, dsn=self._dsn()):
                return ConnectionProbe(ok=True, message="Conexion Oracle exitosa")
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
            with oracledb.connect(user=self.user, password=self.password, dsn=self._dsn()) as connection:
                with connection.cursor() as cursor:
                    cursor.execute("select count(*) from v$session")
                    metrics["connections"] = int(cursor.fetchone()[0])
                    cursor.execute("select count(*) from v$lock")
                    metrics["locks"] = int(cursor.fetchone()[0])
        except Exception:
            # Some users do not have catalog privileges; keep demo metrics available.
            pass
        return metrics
