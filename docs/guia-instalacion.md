# Guia de Instalacion

## Requisitos

- Docker Desktop.
- Docker Compose v2.
- Puertos libres: `3000`, `3001`, `5432`, `5433`, `6379`, `8000`, `9090`.

## Pasos

1. Entrar a la carpeta del proyecto.

```bash
cd dataops-control-center
```

2. Copiar variables de entorno si se necesita personalizar.

```bash
cp .env.example .env
```

3. Levantar la plataforma.

```bash
docker compose up --build
```

4. Abrir servicios.

| Servicio | URL | Credenciales |
|---|---|---|
| Interfaz web | http://localhost:3000 | `admin@dataops.com` / `Admin123!` |
| Swagger backend | http://localhost:8000/docs | usar inicio de sesion JWT |
| Prometheus | http://localhost:9090 | sin credenciales |
| Grafana | http://localhost:3001 | `admin` / `admin` |
| PostgreSQL | localhost:5432 | `dataops` / `dataops` |

## AWS S3

Para habilitar subida real a S3, editar `.env`:

```env
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
AWS_REGION=us-east-1
S3_BUCKET=nombre-del-bucket
```

Luego reconstruir:

```bash
docker compose up --build
```

Si S3 no esta configurado, el sistema registra `local-s3-disabled://...` para permitir la defensa sin nube externa.

## Correo SMTP para alertas

El motor de alertas registra todas las alertas aunque no exista correo configurado. Para activar envio real de correos, editar `.env`:

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=tu_correo@gmail.com
SMTP_PASSWORD=tu_app_password
SMTP_FROM=tu_correo@gmail.com
ALERT_EMAIL_TO=destino@gmail.com
SMTP_USE_TLS=true
```

Luego reconstruir:

```bash
docker compose up --build
```

Probar desde Swagger:

```text
POST /api/v1/alerts/test-email
```

## Motores externos

Para Oracle o SQL Server instalados en Windows, registra el host como `host.docker.internal` desde el frontend o Swagger. Consulta:

```text
docs/conectar-oracle-sqlserver.md
```

## Power BI

Artefactos disponibles:

```text
infra/powerbi/dataops_dashboard_spec.md
infra/powerbi/power_query_dataops.m
infra/powerbi/powerbi_views.sql
infra/powerbi/dataops_powerbi_dataset.xlsx
```

La conexion recomendada es PostgreSQL:

```text
Servidor: localhost
Puerto: 5432
Base: dataops
Usuario: dataops
Password: dataops
```
