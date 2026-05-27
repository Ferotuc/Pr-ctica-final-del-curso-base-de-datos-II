# Conectar Oracle y SQL Server reales

El backend corre dentro de Docker. Por eso, cuando registres bases instaladas en tu Windows, no uses `localhost`; usa:

```text
host.docker.internal
```

## Oracle

Segun tu captura de Oracle SQL Developer:

| Campo | Valor recomendado en DataOps |
|---|---|
| Motor | `Oracle` |
| Host | `host.docker.internal` |
| Port | `1521` |
| Database name | `FREEPDB1` |
| User | `system` |
| Contrasena | tu contrasena de Oracle |

El conector usa `python-oracledb` en modo thin, por lo que no requiere Oracle Instant Client.

## SQL Server Express

Tu captura muestra una instancia local:

```text
.\SQLEXPRESS
```

Desde Docker debes conectarte por TCP/IP. Recomendado:

| Campo | Valor recomendado en DataOps |
|---|---|
| Motor | `SQL Server` |
| Host | `host.docker.internal` |
| Port | `1433` |
| Database name | nombre de tu base |
| User | usuario SQL Server |
| Contrasena | contrasena SQL Server |

## Importante para SQL Server Express

Si usas autenticacion de Windows, el contenedor Docker normalmente no puede autenticarse como tu usuario Windows. Para la demo es mejor crear un login SQL Server.

Ejemplo en SSMS:

```sql
CREATE LOGIN dataops_user WITH PASSWORD = 'DataOps123!';
CREATE USER dataops_user FOR LOGIN dataops_user;
ALTER ROLE db_datareader ADD MEMBER dataops_user;
ALTER ROLE db_datawriter ADD MEMBER dataops_user;
```

Tambien debes habilitar TCP/IP:

1. Abrir SQL Server Configuration Manager.
2. Ir a SQL Server Network Configuration.
3. Entrar a Protocols for SQLEXPRESS.
4. Habilitar TCP/IP.
5. En IPAll configurar TCP Port `1433`.
6. Reiniciar SQL Server Express.
7. Permitir el puerto `1433` en Firewall si hace falta.

## Probar desde Swagger

1. Abrir `http://localhost:8000/docs`.
2. Iniciar sesion con `POST /api/v1/auth/login`.
3. Usar el token en el boton Authorize.
4. Crear conexion con `POST /api/v1/connections`.
5. Probar con `POST /api/v1/connections/{id}/test`.
6. Ejecutar metricas con `POST /api/v1/health/{id}/capture`.

## Ejemplo Oracle

```json
{
  "name": "Oracle Fernando",
  "engine": "Oracle",
  "host": "host.docker.internal",
  "port": 1521,
  "database_name": "FREEPDB1",
  "user_name": "system",
  "password": "TU_PASSWORD"
}
```

## Ejemplo SQL Server

```json
{
  "name": "SQL Server Fernando",
  "engine": "SQL Server",
  "host": "host.docker.internal",
  "port": 1433,
  "database_name": "NOMBRE_DE_TU_BASE",
  "user_name": "dataops_user",
  "password": "TU_PASSWORD"
}
```
