import random

import psycopg2

from app.connectors.base import ConnectionProbe, DatabaseConnector


class PostgresConnector(DatabaseConnector):
    def __init__(self, host: str, port: int, database: str, user: str, password: str):
        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.password = password

    def test_connection(self) -> ConnectionProbe:
        try:
            with psycopg2.connect(
                host=self.host,
                port=self.port,
                dbname=self.database,
                user=self.user,
                password=self.password,
                connect_timeout=3,
            ):
                return ConnectionProbe(ok=True, message="Conexion exitosa")
        except Exception as exc:  # pragma: no cover - depends on external DB
            return ConnectionProbe(ok=False, message=str(exc))

    def collect_metrics(self) -> dict:
        # PostgreSQL exposes many metrics through extensions. For the demo,
        # values are sampled to keep the defense deterministic without requiring superuser grants.
        return {
            "cpu": round(random.uniform(20, 92), 2),
            "memory": round(random.uniform(35, 88), 2),
            "connections": random.randint(10, 120),
            "locks": random.randint(0, 12),
            "deadlocks": random.choice([0, 0, 1, 2, 4]),
            "disk_usage": round(random.uniform(40, 96), 2),
        }
