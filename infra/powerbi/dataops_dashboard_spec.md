# Power BI - Especificacion del Dashboard

## Fuente recomendada

Conectar Power BI Desktop a PostgreSQL:

- Servidor: `localhost`
- Puerto: `5432`
- Base de datos: `dataops`
- Usuario: `dataops`
- Password: `dataops`

Como alternativa, consumir endpoints REST del backend:

- `GET http://localhost:8000/api/v1/bi/kpis`
- `GET http://localhost:8000/api/v1/bi/top-queries`
- `GET http://localhost:8000/api/v1/bi/sla`
- `GET http://localhost:8000/api/v1/bi/replication`
- `GET http://localhost:8000/api/v1/bi/powerbi-dataset`

## Artefactos incluidos

- `power_query_dataops.m`: consulta Power Query para conectar las tablas principales.
- `powerbi_views.sql`: vistas SQL recomendadas para KPIs, top queries, heatmap y SLA.
- `dataops_powerbi_dataset.xlsx`: archivo de apoyo con estructura de dataset y fuentes.

## Vistas obligatorias

1. Rendimiento temporal: line chart con `db_metrics.cpu`, `memory`, `connections`, `locks`.
2. Heatmap de actividad: matriz por hora y dia usando `tx_log.started_at`.
3. Top queries lentas: tabla ordenada por `query_log.duration_ms`.
4. Estado de backups y SLA: tarjetas con `backup_history.sla_met`, `rpo_minutes`, `rto_minutes`.
5. Disponibilidad global: KPI calculado por `connections.health_status`.

## Medidas DAX sugeridas

```DAX
Disponibilidad % =
DIVIDE(
    COUNTROWS(FILTER(connections, connections[health_status] = "Healthy")),
    COUNTROWS(connections),
    1
) * 100

Cumple SLA =
IF(COUNTROWS(FILTER(backup_history, backup_history[sla_met] = FALSE())) = 0, "Si", "No")

Hit Ratio Redis =
DIVIDE(
    COUNTROWS(FILTER(cache_metrics, cache_metrics[event] = "hit")),
    COUNTROWS(cache_metrics),
    0
)
```
