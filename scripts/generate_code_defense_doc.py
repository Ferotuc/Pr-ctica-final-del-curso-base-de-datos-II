from __future__ import annotations

from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import ListFlowable, ListItem, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parents[1]
DOCX_TARGET = ROOT / "docs" / "DataOps-Control-Center-Guia-Defensa-Codigo-Endpoints.docx"
PDF_TARGET = ROOT / "docs" / "DataOps-Control-Center-Guia-Defensa-Codigo-Endpoints.pdf"


ENDPOINTS = [
    ("GET", "/", "Estado basico del backend", "Prueba rapida de vida del servicio."),
    ("GET", "/metrics", "Metricas Prometheus", "Permite que Prometheus observe el backend."),
    ("POST", "/api/v1/auth/login", "Login JWT", "Devuelve token para consumir endpoints protegidos."),
    ("POST", "/api/v1/auth/register", "Crear usuario", "Alta de administradores."),
    ("GET", "/api/v1/auth/me", "Usuario actual", "Valida token activo."),
    ("GET", "/api/v1/connections", "Listar motores", "Muestra PostgreSQL, Oracle y SQL Server registrados."),
    ("POST", "/api/v1/connections", "Registrar motor", "Guarda host, puerto, motor y credenciales cifradas."),
    ("GET", "/api/v1/connections/{id}", "Detalle de motor", "Consulta una conexion especifica."),
    ("DELETE", "/api/v1/connections/{id}", "Eliminar motor", "Limpia registros duplicados."),
    ("POST", "/api/v1/connections/{id}/test", "Probar conexion", "Selecciona motor activo y valida conectividad."),
    ("GET", "/api/v1/health/summary", "Resumen de salud", "Agrupa estados Healthy/Warning/Critical."),
    ("POST", "/api/v1/health/run", "Health check general", "Captura metricas de todos los motores."),
    ("GET", "/api/v1/health/{id}", "Historico de metricas", "Alimenta grafica de salud."),
    ("POST", "/api/v1/health/{id}/capture", "Captura individual", "Obtiene metricas de un motor."),
    ("GET", "/api/v1/queries/slow", "Consultas lentas", "Lista queries Slow/Critical."),
    ("POST", "/api/v1/queries/analyze", "Analizar consulta", "Clasifica duracion y registra recomendacion."),
    ("GET", "/api/v1/queries/{id}/plan", "Plan de ejecucion", "Muestra plan/recomendacion de una query."),
    ("POST", "/api/v1/queries/{id}/optimize", "Optimizar consulta", "Registra mejora estimada."),
    ("POST", "/api/v1/concurrency/simulate", "Simular usuarios", "Genera prueba de concurrencia de 100 usuarios."),
    ("GET", "/api/v1/concurrency/logs", "Logs concurrencia", "Consulta historial de simulaciones."),
    ("GET", "/api/v1/concurrency/deadlocks", "Deadlocks", "Muestra eventos de bloqueo/deadlock."),
    ("GET", "/api/v1/backups", "Listar backups", "Muestra FULL, DIFF, INC, hash, RPO/RTO y nube."),
    ("POST", "/api/v1/backups/full", "Backup FULL", "Copia completa; PostgreSQL usa pg_dump cuando aplica."),
    ("POST", "/api/v1/backups/diff", "Backup DIFF", "Copia diferencial auditable."),
    ("POST", "/api/v1/backups/inc", "Backup INC", "Copia incremental auditable."),
    ("POST", "/api/v1/backups/{id}/upload-s3", "Subir a nube", "Sube a Supabase Storage si hay clave; si no, modo local."),
    ("GET", "/api/v1/backups/{id}/integrity", "Verificar integridad", "Valida SHA256 del respaldo."),
    ("POST", "/api/v1/backups/{id}/restore", "Restaurar", "Registra recuperacion y RTO/RPO."),
    ("GET", "/api/v1/backups/restore-history", "Historial restore", "Audita restauraciones."),
    ("GET", "/api/v1/replication/status", "Estado replicacion", "Lista lag y severidad."),
    ("POST", "/api/v1/replication/simulate-lag", "Simular lag", "Crea retraso critico y alerta."),
    ("GET", "/api/v1/cache/stats", "Stats Redis", "Muestra hit/miss de cache."),
    ("GET", "/api/v1/cache/comparison", "Comparar cache", "Demuestra mejora con Redis."),
    ("POST", "/api/v1/cache/invalidate", "Invalidar cache", "Limpia clave cacheada."),
    ("GET", "/api/v1/alerts", "Listar alertas", "Muestra eventos OPEN/RESOLVED."),
    ("POST", "/api/v1/alerts/{id}/resolve", "Resolver alerta", "Cierra una alerta."),
    ("GET", "/api/v1/alerts/rules", "Reglas de alerta", "Lista umbrales configurados."),
    ("POST", "/api/v1/alerts/rules", "Crear regla", "Agrega umbral operativo."),
    ("PUT", "/api/v1/alerts/rules/{id}", "Actualizar regla", "Edita umbral/severidad."),
    ("POST", "/api/v1/alerts/test-email", "Probar correo", "Valida SMTP si esta configurado."),
    ("GET", "/api/v1/bi/kpis", "KPIs", "Alimenta tarjetas de dashboard."),
    ("GET", "/api/v1/bi/top-queries", "Top queries", "Datos para BI/rendimiento."),
    ("GET", "/api/v1/bi/sla", "SLA backups", "Datos de RPO/RTO y cumplimiento."),
    ("GET", "/api/v1/bi/availability", "Disponibilidad", "Indicador ejecutivo."),
    ("GET", "/api/v1/bi/replication", "BI replicacion", "Datos para reportes."),
    ("GET", "/api/v1/bi/powerbi-dataset", "Dataset Power BI", "Exporta dataset consumible por Power BI."),
]


CONNECTIONS = [
    ("Frontend", "http://localhost:3000", "Interfaz React que usa la API."),
    ("Backend", "http://localhost:8000", "FastAPI, reglas de negocio y Swagger."),
    ("Swagger", "http://localhost:8000/docs", "Prueba manual de endpoints."),
    ("Prometheus", "http://localhost:9090", "Observabilidad de metricas tecnicas."),
    ("Grafana", "http://localhost:3001", "Dashboard tecnico con Prometheus."),
    ("PostgreSQL Docker", "postgres:5432 / localhost:5432", "Base principal incluida en Docker."),
    ("Redis Docker", "redis:6379 / localhost:6379", "Cache de consultas y KPIs."),
    ("SQL Server local", "host.docker.internal:1433", "Motor externo desde Docker hacia Windows."),
    ("Oracle local", "host.docker.internal:1521", "Motor externo desde Docker hacia Windows."),
    ("Supabase Storage", "supabase://dataops-backups/dataops/...", "Destino de backups en nube."),
]


def docx_run(run, size: int = 10, bold: bool = False, color: str = "111827") -> None:
    run.font.name = "Arial"
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = RGBColor.from_string(color)


def add_heading(doc: Document, text: str, level: int = 1) -> None:
    p = doc.add_paragraph()
    p.style = doc.styles[f"Heading {level}"]
    run = p.add_run(text)
    docx_run(run, 16 if level == 1 else 13, True, "1d4ed8" if level == 1 else "0f172a")


def add_body(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    run = p.add_run(text)
    docx_run(run, 10)
    p.paragraph_format.space_after = Pt(6)


def add_bullets(doc: Document, items: list[str]) -> None:
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        docx_run(p.add_run(item), 10)


def add_table_docx(doc: Document, headers: list[str], rows: list[tuple[str, ...]]) -> None:
    tbl = doc.add_table(rows=1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.LEFT
    tbl.style = "Table Grid"
    for idx, header in enumerate(headers):
        cell = tbl.rows[0].cells[idx]
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        docx_run(cell.paragraphs[0].add_run(header), 8, True, "0f172a")
    for row in rows:
        cells = tbl.add_row().cells
        for idx, value in enumerate(row):
            cells[idx].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            docx_run(cells[idx].paragraphs[0].add_run(value), 7)
    doc.add_paragraph()


def build_docx() -> None:
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.65)
    section.right_margin = Inches(0.65)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    docx_run(p.add_run("DataOps Control Center"), 24, True, "0f172a")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    docx_run(p.add_run("Guia de defensa tecnica: conexiones, endpoints y explicacion del codigo"), 12, False, "475569")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    docx_run(p.add_run(f"Fecha: {date.today().isoformat()}"), 10, False, "475569")

    add_heading(doc, "1. Idea central para explicar el proyecto")
    add_body(
        doc,
        "DataOps Control Center se diseno como una consola centralizada para administradores de bases de datos. El frontend muestra una vista operacional; el backend contiene la logica de negocio; PostgreSQL guarda el estado del sistema; Redis acelera consultas; Prometheus y Grafana observan metricas; Supabase Storage funciona como nube para backups.",
    )
    add_body(
        doc,
        "Frase de defensa: Separé frontend, backend, base de datos, cache, monitoreo y nube porque esa es una arquitectura empresarial mantenible. Cada componente tiene una responsabilidad clara y puede probarse de forma independiente.",
    )

    add_heading(doc, "2. Conexiones y servicios locales")
    add_table_docx(doc, ["Servicio", "Conexion", "Para que sirve"], CONNECTIONS)

    add_heading(doc, "3. Flujo frontend-backend")
    add_bullets(
        doc,
        [
            "El usuario entra a React en localhost:3000.",
            "Login.tsx envia email y password a POST /auth/login.",
            "AuthContext guarda el token JWT en localStorage.",
            "api/client.ts agrega Authorization: Bearer <token> a cada request.",
            "Dashboard.tsx carga conexiones, KPIs, consultas, backups, replicacion y alertas.",
            "Los botones de demostracion llaman endpoints POST y luego recargan los datos con load().",
        ],
    )

    add_heading(doc, "4. Endpoints principales")
    add_table_docx(doc, ["Metodo", "Endpoint", "Funcion", "Como defenderlo"], ENDPOINTS)

    add_heading(doc, "5. Backend: por que esta organizado asi")
    add_bullets(
        doc,
        [
            "main.py crea la aplicacion FastAPI, activa CORS, registra routers, inicializa tablas, datos semilla y scheduler.",
            "api/routes separa endpoints por dominio: auth, connections, health, queries, backups, replication, cache, alerts y BI.",
            "services contiene la logica de negocio para que los routers no tengan codigo pesado.",
            "connectors aisla PostgreSQL, Oracle y SQL Server; asi se pueden agregar motores sin romper la API.",
            "db/models define entidades persistentes y db/session centraliza la conexion SQLAlchemy.",
            "core/config lee variables .env para no quemar credenciales en codigo.",
            "core/security maneja hash de passwords, JWT y cifrado de credenciales de motores.",
        ],
    )

    add_heading(doc, "6. Frontend: por que esta organizado asi")
    add_bullets(
        doc,
        [
            "App.tsx decide si mostrar Login o Dashboard segun autenticacion.",
            "AuthContext.tsx centraliza login, logout y token para no repetir logica.",
            "api/client.ts es el punto unico para hablar con FastAPI.",
            "Dashboard.tsx concentra la experiencia de demo: KPIs, motores, acciones, backups, replicacion y alertas.",
            "types/index.ts define contratos TypeScript para que frontend y backend hablen el mismo idioma.",
            "styles.css mantiene la interfaz consistente y preparada para presentacion.",
        ],
    )

    add_heading(doc, "7. Modulos y complejidad explicable")
    add_table_docx(
        doc,
        ["Modulo", "Archivos clave", "Explicacion para defensa"],
        [
            ("Autenticacion", "auth.py, security.py, AuthContext.tsx", "Protege la API con JWT y separa sesiones de usuario."),
            ("Motores", "connections.py, connection_service.py, connectors/*", "Permite registrar y probar motores reales o externos."),
            ("Salud", "health.py, health_service.py, metrics_service.py", "Captura metricas, clasifica estados y alimenta Prometheus."),
            ("Consultas", "queries.py, query_analyzer_service.py", "Clasifica queries por tiempo y simula optimizacion."),
            ("Backups", "backups.py, backup_service.py", "Crea FULL/DIFF/INC, hash, nube y restore."),
            ("Replicacion", "replication.py, replication_service.py", "Registra lag y genera alerta si supera umbral."),
            ("Cache", "cache.py, cache_service.py", "Usa Redis para comparar respuesta con/sin cache."),
            ("Alertas", "alerts.py, alert_service.py", "Reglas, eventos y correo configurable."),
            ("BI", "bi.py, bi_service.py", "Agrupa datos para dashboard y Power BI."),
        ],
    )

    add_heading(doc, "8. Por que Supabase Storage para nube")
    add_body(
        doc,
        "El proyecto soporta AWS S3 y modo local. Se agrego Supabase Storage porque ofrece una nube gratuita y sencilla para demostrar replicacion real de backups. Cuando el backend sube un archivo correctamente, el campo remote_url cambia a supabase://dataops-backups/dataops/archivo.sql.",
    )
    add_body(
        doc,
        "Frase de defensa: En produccion usaria S3, R2 o Google Cloud Storage. Para la demo use Supabase por costo cero y facilidad, manteniendo la misma idea de almacenamiento de objetos externo.",
    )

    add_heading(doc, "9. Como defender preguntas dificiles")
    add_table_docx(
        doc,
        ["Pregunta", "Respuesta recomendada"],
        [
            ("Por que FastAPI?", "Porque genera Swagger automaticamente, es rapido, claro y permite tipar contratos con Pydantic."),
            ("Por que Docker?", "Porque garantiza que el proyecto se ejecute igual en cualquier computadora con docker compose up --build."),
            ("Por que PostgreSQL si el PDF menciona varios motores?", "PostgreSQL queda incluido para demo reproducible; Oracle y SQL Server se conectan como motores externos extensibles."),
            ("El backup DIFF/INC es real?", "En MVP es auditable por metadatos y cadena; FULL PostgreSQL usa pg_dump cuando aplica. En produccion se reemplaza por herramientas nativas como RMAN o SQL Server Backup."),
            ("Que pasa si la nube falla?", "El sistema mantiene local_path y registra error remoto; asi no se pierde el backup local."),
            ("Donde se ve seguridad?", "JWT, passwords con hash, credenciales de motores cifradas y secretos fuera del codigo en .env."),
            ("Como se monitorea?", "Prometheus consume /metrics y Grafana visualiza indicadores tecnicos."),
        ],
    )

    add_heading(doc, "10. Ruta de demostracion recomendada")
    add_bullets(
        doc,
        [
            "Entrar a localhost:3000 con admin@dataops.com / Admin123!.",
            "Probar un motor registrado y explicar que queda como motor activo.",
            "Presionar Analizar consulta lenta y luego Optimizar consulta.",
            "Ejecutar Simular 100 usuarios y mostrar cambios de salud/alertas.",
            "Crear FULL, DIFF e INC; luego ir a Respaldos.",
            "Presionar Nube y mostrar supabase://dataops-backups/...",
            "Presionar Verificar y explicar SHA256.",
            "Presionar Restaurar y explicar RPO/RTO.",
            "Ir a Prometheus y consultar up o http_requests_total.",
            "Abrir Swagger para demostrar endpoints documentados.",
        ],
    )

    doc.core_properties.title = "DataOps Control Center - Guia de Defensa Tecnica"
    doc.save(DOCX_TARGET)


def pdf_styles() -> dict:
    st = getSampleStyleSheet()
    st.add(ParagraphStyle(name="Title2", parent=st["Title"], fontSize=22, leading=26, textColor=colors.HexColor("#0f172a"), alignment=TA_CENTER))
    st.add(ParagraphStyle(name="Section", parent=st["Heading1"], fontSize=15, leading=18, textColor=colors.HexColor("#1d4ed8"), spaceBefore=10, spaceAfter=6))
    st.add(ParagraphStyle(name="Body2", parent=st["BodyText"], fontSize=8.6, leading=11, spaceAfter=5))
    st.add(ParagraphStyle(name="Small2", parent=st["BodyText"], fontSize=6.5, leading=8))
    return st


def pdf_table(headers: list[str], rows: list[tuple[str, ...]], widths: list[float], small) -> Table:
    data = [[Paragraph(h, small) for h in headers]]
    data.extend([[Paragraph(str(v), small) for v in row] for row in rows])
    tbl = Table(data, colWidths=widths, repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dbeafe")),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#cbd5e1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return tbl


def pdf_bullets(items: list[str], body) -> ListFlowable:
    return ListFlowable([ListItem(Paragraph(item, body), leftIndent=6) for item in items], bulletType="bullet", leftIndent=12)


def build_pdf() -> None:
    st = pdf_styles()
    story = [
        Spacer(1, 0.7 * inch),
        Paragraph("DataOps Control Center", st["Title2"]),
        Paragraph("Guia de defensa tecnica: conexiones, endpoints y explicacion del codigo", st["Body2"]),
        Paragraph(f"Fecha: {date.today().isoformat()}", st["Body2"]),
        Spacer(1, 0.2 * inch),
        Paragraph("1. Idea central para explicar el proyecto", st["Section"]),
        Paragraph("DataOps Control Center se diseno como una consola centralizada. El frontend muestra la operacion, el backend aplica reglas de negocio, PostgreSQL persiste datos, Redis acelera consultas, Prometheus/Grafana observan metricas y Supabase Storage evidencia nube.", st["Body2"]),
        Paragraph("2. Conexiones y servicios locales", st["Section"]),
        pdf_table(["Servicio", "Conexion", "Para que sirve"], CONNECTIONS, [90, 140, 245], st["Small2"]),
        Paragraph("3. Flujo frontend-backend", st["Section"]),
        pdf_bullets(["React llama a FastAPI mediante api/client.ts.", "AuthContext guarda JWT en localStorage.", "Dashboard.tsx carga KPIs, conexiones, consultas, backups, replicacion y alertas.", "Cada boton ejecuta un endpoint y luego recarga datos."], st["Body2"]),
        PageBreak(),
        Paragraph("4. Endpoints principales", st["Section"]),
        pdf_table(["Metodo", "Endpoint", "Funcion", "Defensa"], ENDPOINTS, [40, 145, 120, 170], st["Small2"]),
        PageBreak(),
        Paragraph("5. Backend: por que esta organizado asi", st["Section"]),
        pdf_bullets(["main.py inicializa FastAPI, CORS, routers, tablas, seed y scheduler.", "api/routes separa endpoints por dominio.", "services contiene logica de negocio.", "connectors aisla PostgreSQL, Oracle y SQL Server.", "core/config y security evitan credenciales quemadas y protegen la API."], st["Body2"]),
        Paragraph("6. Frontend: por que esta organizado asi", st["Section"]),
        pdf_bullets(["App.tsx decide Login/Dashboard.", "AuthContext centraliza sesion.", "api/client.ts centraliza HTTP y JWT.", "Dashboard.tsx organiza la demo operativa.", "types/index.ts define contratos TypeScript."], st["Body2"]),
        Paragraph("7. Modulos y complejidad explicable", st["Section"]),
        pdf_table(["Modulo", "Archivos clave", "Explicacion"], [
            ("Autenticacion", "auth.py, security.py, AuthContext.tsx", "JWT, hash y sesion."),
            ("Motores", "connections.py, connectors/*", "Registro y prueba de motores reales."),
            ("Salud", "health.py, metrics_service.py", "Metricas y estados."),
            ("Consultas", "queries.py, query_analyzer_service.py", "Slow queries y optimizacion."),
            ("Backups", "backups.py, backup_service.py", "FULL/DIFF/INC, hash, nube, restore."),
            ("Replicacion", "replication.py", "Lag y alerta."),
            ("Cache", "cache.py, cache_service.py", "Redis hit/miss."),
            ("BI", "bi.py, bi_service.py", "KPIs y Power BI."),
        ], [80, 170, 225], st["Small2"]),
        Paragraph("8. Respuestas para defensa", st["Section"]),
        pdf_table(["Pregunta", "Respuesta"], [
            ("Por que FastAPI?", "Swagger automatico, rapidez y contratos claros."),
            ("Por que Docker?", "Ejecucion reproducible con docker compose up --build."),
            ("Por que PostgreSQL?", "Demo garantizada; Oracle/SQL Server son externos y extensibles."),
            ("DIFF/INC es real?", "En MVP es cadena auditable; produccion usaria RMAN o SQL Server Backup."),
            ("Como se ve nube?", "remote_url supabase://dataops-backups/..."),
            ("Como se ve seguridad?", "JWT, hash, cifrado y .env."),
        ], [130, 345], st["Small2"]),
    ]
    doc = SimpleDocTemplate(str(PDF_TARGET), pagesize=letter, leftMargin=0.45 * inch, rightMargin=0.45 * inch, topMargin=0.45 * inch, bottomMargin=0.45 * inch)
    doc.build(story)


def main() -> None:
    build_docx()
    build_pdf()
    print(DOCX_TARGET)
    print(PDF_TARGET)


if __name__ == "__main__":
    main()
