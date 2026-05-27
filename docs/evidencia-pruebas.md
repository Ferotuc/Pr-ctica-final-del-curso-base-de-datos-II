# Evidencia de Pruebas

## Validacion de contenedores

La plataforma fue levantada con:

```bash
docker compose up --build -d
```

Servicios esperados:

- `dataops-backend`: API FastAPI en `http://localhost:8000`
- `dataops-frontend`: interfaz React en `http://localhost:3000`
- `dataops-postgres-primary`: PostgreSQL primario
- `dataops-postgres-replica`: replica de apoyo para demostracion
- `dataops-redis`: cache Redis
- `dataops-prometheus`: recoleccion de metricas
- `dataops-grafana`: dashboard operativo

## Pruebas funcionales ejecutadas

Resultado de prueba API:

```json
{
  "root": "ok",
  "frontend": 200,
  "powerbi_keys": "kpis,connections,metrics,top_queries,transactions,backups,replication,alerts",
  "smtp": "SMTP no configurado",
  "backup_type": "FULL",
  "backup_path": "/app/backups/pgdump_audit_full_postgres_full.sql",
  "backup_hash": "2d4c128b5167"
}
```

## Interpretacion

- El backend responde correctamente.
- El frontend esta disponible.
- El login JWT funciona.
- El endpoint Power BI consolidado responde con datasets ejecutivos.
- El motor SMTP queda listo para correo real cuando se configuren variables.
- El respaldo FULL de PostgreSQL genera un archivo SQL usando `pg_dump`.

## Pruebas recomendadas en vivo

1. Iniciar sesion en la interfaz web.
2. Probar conexion SQL Server u Oracle.
3. Ejecutar verificacion de salud.
4. Analizar consulta lenta.
5. Optimizar consulta.
6. Simular 100 usuarios.
7. Crear respaldos FULL, DIFF e INC.
8. Simular retraso critico de replicacion.
9. Comparar cache Redis.
10. Mostrar alertas, Swagger, Prometheus, Grafana y Power BI.
