from dataclasses import dataclass


@dataclass
class ConnectionProbe:
    ok: bool
    message: str


class DatabaseConnector:
    def test_connection(self) -> ConnectionProbe:
        raise NotImplementedError

    def collect_metrics(self) -> dict:
        raise NotImplementedError
