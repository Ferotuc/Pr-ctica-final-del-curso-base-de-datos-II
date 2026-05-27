# Backlog Tecnico

| Prioridad | Historia | Criterio de aceptacion |
|---|---|---|
| Alta | Como usuario quiero autenticarme con JWT. | El inicio de sesion devuelve token y protege endpoints. |
| Alta | Como DBA quiero registrar motores. | Se guarda conexion cifrada y se prueba conectividad. |
| Alta | Como sistema quiero health checks. | Se capturan metricas y estados cada minuto. |
| Alta | Como DBA quiero ver estados Saludable/Advertencia/Critico. | La interfaz y la API reflejan umbrales. |
| Alta | Como DBA quiero detectar consultas lentas. | La consulta se clasifica por duracion. |
| Alta | Como DBA quiero evidenciar optimizacion. | Se registra tiempo antes y despues. |
| Alta | Como docente quiero ver concurrencia. | Simulacion genera 100 transacciones. |
| Alta | Como sistema quiero resolver deadlocks. | Deadlocks quedan registrados con resolucion. |
| Alta | Como DBA quiero backups FULL/DIFF/INC. | Cada tipo se registra en `backup_history`. |
| Alta | Como DBA quiero restaurar un backup. | `restore_history` registra RPO/RTO. |
| Media | Como DBA quiero replicar a S3. | Se registra URL remota o modo local auditable. |
| Media | Como operador quiero cache Redis. | Se registran hit, miss, TTL e invalidacion. |
| Media | Como operador quiero alertas configurables. | Reglas CRUD sin redeploy. |
| Media | Como ejecutivo quiero BI. | Endpoints y especificacion Power BI disponibles. |
| Baja | Como equipo quiero ampliar conectores. | Oracle y SQL Server tienen stubs extensibles. |
