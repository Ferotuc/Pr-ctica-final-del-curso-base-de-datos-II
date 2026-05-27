# Informe Tecnico - DataOps Control Center

## Objetivo

Construir una plataforma empresarial para administracion de bases de datos que integre monitoreo activo, analisis de rendimiento, concurrencia, respaldos, recuperacion, replicacion, cache, alertas, observabilidad y BI.

## Modulos implementados

| Modulo | Implementacion |
|---|---|
| Registro de motores | CRUD de conexiones, credenciales cifradas con Fernet y test de conexion. |
| Verificacion de salud | Job cada 60 segundos con CPU, memoria, conexiones, locks, deadlocks y disco. |
| Analizador de consultas lentas | Clasificacion Fast, Medium, Slow y Critical; plan serializado y optimizacion simulada. |
| Concurrencia | Simulacion de 100 usuarios con locks, timeouts y deadlocks resueltos por rollback controlado. |
| Respaldos y recuperacion | FULL con `pg_dump` para PostgreSQL cuando aplica; DIFF, INC, restore points, SHA256, restauracion y RPO/RTO. |
| Nube | Replicacion a AWS S3 si se configuran credenciales; modo local auditable si no. |
| Replicacion | Registro de lag por escenario: 2s, 5s y 20s. |
| Redis | Cache con TTL, hit/miss, invalidacion y comparativa de tiempos. |
| Power BI | Especificacion de modelo, consultas Power Query, vistas SQL, dataset XLSX, endpoints BI y medidas DAX sugeridas. |
| Alertas | Reglas configurables para CPU, deadlocks, backup fallido, lag, disco y conexiones; envio SMTP configurable. |

## Analisis CAP

La arquitectura prioriza disponibilidad y tolerancia a particiones en la capa de lectura mediante una replica. La consistencia fuerte se conserva en escrituras dirigidas al primario. Para lecturas ejecutivas y dashboards se acepta consistencia eventual, visible mediante el indicador de lag de replicacion.

En carga normal, un lag de 2 segundos es aceptable porque mantiene alta disponibilidad con datos casi frescos. En carga media, 5 segundos se clasifica como advertencia. En carga alta, 20 segundos se considera critico y dispara alerta para evitar decisiones operativas con datos obsoletos.

## RPO y RTO

Objetivos definidos:

- RPO: 15 minutos.
- RTO: 45 minutos.

El sistema registra ambos valores en `backup_history` y `restore_history`. En la demo, la restauracion controlada mantiene el RTO por debajo del objetivo. Para produccion, el RPO se cumpliria programando backups incrementales cada 15 minutos y replicandolos a S3.

## Seguridad

- JWT para autenticacion.
- Contrasenas de usuarios con hash bcrypt.
- Credenciales de motores cifradas con Fernet.
- Secretos externos por variables de entorno.
- Swagger protegido por flujos que requieren token para endpoints de negocio.

## Observabilidad

Prometheus recolecta `/metrics` del backend. Grafana provisiona un dashboard con CPU, memoria, locks, deadlocks, alertas y eventos Redis. El frontend consume la API para una vista ejecutiva en tiempo real.

## Power BI

La carpeta `infra/powerbi` contiene la especificacion del dashboard, consultas Power Query, vistas SQL y un dataset XLSX de apoyo. Power BI puede conectarse directamente a PostgreSQL (`localhost:5432/dataops`) o consumir el endpoint `/api/v1/bi/powerbi-dataset` si se desea una fuente JSON autenticada.

## Limitaciones controladas

Para que el proyecto sea ejecutable en una computadora universitaria sin licencias externas, PostgreSQL queda incluido en Docker como motor garantizado. Oracle y SQL Server tambien pueden conectarse como motores reales externos mediante `python-oracledb` y `pymssql`, siempre que las bases locales expongan TCP/IP hacia Docker usando `host.docker.internal`. El respaldo usa artefactos JSON auditables; en produccion puede reemplazarse por `pg_dump`, RMAN, SQL Server Backup, snapshots de volumen o herramientas nativas del motor.
