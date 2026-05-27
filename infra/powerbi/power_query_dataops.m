// Power Query M - DataOps Control Center
// Opcion recomendada: Power BI Desktop -> Obtener datos -> Consulta en blanco -> Editor avanzado.
// Cambia "localhost" si Power BI se ejecuta en otra maquina.

let
    Source = PostgreSQL.Database("localhost:5432", "dataops"),
    connections = Source{[Schema="public",Item="connections"]}[Data],
    db_metrics = Source{[Schema="public",Item="db_metrics"]}[Data],
    query_log = Source{[Schema="public",Item="query_log"]}[Data],
    tx_log = Source{[Schema="public",Item="tx_log"]}[Data],
    backup_history = Source{[Schema="public",Item="backup_history"]}[Data],
    replication_status = Source{[Schema="public",Item="replication_status"]}[Data],
    cache_metrics = Source{[Schema="public",Item="cache_metrics"]}[Data],
    alert_log = Source{[Schema="public",Item="alert_log"]}[Data]
in
    [
        connections = connections,
        db_metrics = db_metrics,
        query_log = query_log,
        tx_log = tx_log,
        backup_history = backup_history,
        replication_status = replication_status,
        cache_metrics = cache_metrics,
        alert_log = alert_log
    ]
