# Arquitectura - DataOps Control Center

## Vision

DataOps Control Center es una plataforma centralizada para monitorear bases de datos, analizar rendimiento, gestionar backups, simular concurrencia, medir replicacion, operar cache con Redis y exponer KPIs a Power BI, Grafana y un frontend ejecutivo.

## Diagrama

```mermaid
flowchart LR
    U[Usuario / Docente] --> FE[React + TypeScript]
    FE --> API[Backend FastAPI]
    API --> JWT[Autenticacion JWT]
    API --> PG[(PostgreSQL Primary)]
    API --> REDIS[(Redis)]
    API --> S3[AWS S3]
    API --> JOBS[APScheduler Jobs]
    JOBS --> HC[Verificaciones de salud]
    JOBS --> ALERTS[Motor de alertas]
    PG --> REPLICA[(PostgreSQL Replica)]
    API --> PROM[Prometheus /metrics]
    PROM --> GRAF[Grafana]
    PG --> PBI[Power BI]
    API --> PBI
```

## Capas

- Presentacion: React + TypeScript, dashboard responsivo y acciones de demostracion.
- API: FastAPI, Swagger, JWT, validacion Pydantic y routers por modulo.
- Dominio: servicios de verificacion de salud, consultas lentas, concurrencia, respaldos, cache, replicacion, alertas y BI.
- Datos: PostgreSQL con SQLAlchemy.
- Infraestructura: Docker Compose, Redis, Prometheus, Grafana y S3 configurable.

## Decisiones

- PostgreSQL se implementa como motor real para garantizar una demo local ejecutable.
- Oracle y SQL Server quedan como conectores extensibles, documentados en la arquitectura.
- Los respaldos se generan como artefactos auditables de demo y se replican a S3 cuando existen credenciales.
- El motor de alertas usa reglas en base de datos, por lo que se puede cambiar sin redeploy.
