# DataOps Control Center

Plataforma universitaria de nivel empresarial para monitoreo, gestion, backup, recuperacion, replicacion, cache, alertas, observabilidad y BI de bases de datos.

## Stack

- Interfaz web: React + TypeScript.
- API backend: FastAPI + SQLAlchemy.
- Base de datos: PostgreSQL.
- Cache: Redis.
- Monitoreo: Prometheus + Grafana.
- Autenticacion: JWT.
- Cloud backup: AWS S3 configurable.
- Infraestructura: Docker Compose.

## Ejecucion

```bash
docker compose up --build
```

## Accesos

| Servicio | URL | Credenciales |
|---|---|---|
| Interfaz web | http://localhost:3000 | `admin@dataops.com` / `Admin123!` |
| Swagger | http://localhost:8000/docs | Login JWT |
| Prometheus | http://localhost:9090 | N/A |
| Grafana | http://localhost:3001 | `admin` / `admin` |
| PostgreSQL | localhost:5432 | `dataops` / `dataops` |

## Modulos

1. Registro de motores.
2. Verificacion de salud automatica.
3. Analizador de consultas lentas.
4. Concurrencia con 100 usuarios.
5. Respaldos, recuperacion y S3.
6. Replicacion primario-replica.
7. Cache Redis.
8. Inteligencia de negocio.
9. Motor de alertas configurable.

## Demo rapida

1. Iniciar sesion en el frontend.
2. Ejecutar health check.
3. Analizar consulta lenta.
4. Simular 100 usuarios.
5. Crear backups FULL, DIFF e INC.
6. Simular lag critico.
7. Ejecutar comparativa de cache.
8. Revisar Grafana.

## Documentacion

- [Arquitectura](docs/arquitectura.md)
- [Informe tecnico](docs/informe-tecnico.md)
- [Informe tecnico PDF](docs/DataOps-Control-Center-Informe-Tecnico.pdf)
- [Guia de instalacion](docs/guia-instalacion.md)
- [Guia de defensa oral](docs/guia-defensa-oral.md)
- [Evidencia de pruebas](docs/evidencia-pruebas.md)
- [Backlog tecnico](docs/backlog-tecnico.md)
- [Conectar Oracle y SQL Server reales](docs/conectar-oracle-sqlserver.md)
- [Power BI](infra/powerbi/dataops_dashboard_spec.md)
- [Power BI Query M](infra/powerbi/power_query_dataops.m)
- [Power BI Dataset XLSX](infra/powerbi/dataops_powerbi_dataset.xlsx)
