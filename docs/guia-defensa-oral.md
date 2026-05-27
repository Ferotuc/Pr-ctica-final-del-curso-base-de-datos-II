# Guia de Defensa Oral

## Apertura sugerida

DataOps Control Center es una plataforma centralizada inspirada en Oracle Enterprise Manager, SQL Monitor y Grafana. Integra monitoreo activo, rendimiento, concurrencia, backup, recovery, replicacion, cache, alertas y BI sobre una arquitectura Docker ejecutable.

## Recorrido de demostracion

1. Levantar todo con `docker compose up --build`.
2. Entrar al frontend en `http://localhost:3000`.
3. Registrar o probar un motor real desde el panel `Registrar motor real`.
4. Mostrar Swagger en `http://localhost:8000/docs`.
5. Ejecutar health check manual y explicar el job automatico cada minuto.
6. Analizar una consulta lenta y mostrar clasificacion `Slow`.
7. Optimizar la consulta desde la interfaz web o Swagger con `/queries/{id}/optimize`.
8. Simular 100 usuarios con `/concurrency/simulate`.
9. Mostrar deadlocks en `/concurrency/deadlocks`.
10. Ejecutar backups `FULL`, `DIFF`, `INC`.
11. Mostrar hash SHA256, URL S3/local y cumplimiento SLA.
12. Simular lag critico de 20 segundos.
13. Ejecutar comparativa Redis y explicar hit/miss.
14. Abrir Grafana y mostrar metricas Prometheus.
15. Explicar Power BI con el archivo `infra/powerbi/dataops_dashboard_spec.md`.
16. Mostrar el informe tecnico PDF `docs/DataOps-Control-Center-Informe-Tecnico.pdf`.
17. Explicar el endpoint de prueba SMTP `POST /api/v1/alerts/test-email`.

## Preguntas probables

### Por que FastAPI

FastAPI permite OpenAPI automatico, tipado con Pydantic, alto rendimiento y separacion limpia por routers y servicios.

### Como protege credenciales

Los passwords de usuarios usan bcrypt. Las credenciales de motores se cifran con Fernet y la clave se inyecta por variable de entorno.

### Como funcionan los respaldos

Para PostgreSQL, el respaldo FULL intenta usar `pg_dump` real dentro del contenedor backend. Para DIFF e INC, la plataforma registra la cadena y metadatos auditables para demostrar dependencia, RPO/RTO y restauracion. En produccion, DIFF/INC se implementarian con WAL archiving, pgBackRest, RMAN para Oracle o SQL Server Backup.

### Como funcionan las alertas por correo

Todas las alertas quedan registradas en `alert_log`. Si se configuran variables SMTP, las reglas cuyo action incluye correo envian email real. Si SMTP no esta configurado, la demo sigue funcionando y registra la razon `SMTP no configurado`.

### Como cumple RPO/RTO

RPO objetivo: 15 minutos. RTO objetivo: 45 minutos. Los backups registran metadatos y la restauracion mide el tiempo real de recuperacion. La estrategia final combina FULL nocturno, DIFF periodico e INC frecuente.

### Como aplica CAP

La escritura va al primario para consistencia. La replica mejora disponibilidad y tolerancia a fallos. Las lecturas de dashboard aceptan consistencia eventual, controlada por el lag.

### Que haria para produccion

Usaria streaming replication real, pgBackRest o WAL archiving, secretos en AWS Secrets Manager, HTTPS, CI/CD, pruebas de carga, Alertmanager real y dashboards Power BI publicados.
