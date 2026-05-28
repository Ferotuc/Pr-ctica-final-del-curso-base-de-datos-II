from __future__ import annotations

from datetime import date
from pathlib import Path

from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    KeepTogether,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "docs" / "DataOps-Control-Center-Documento-Final.pdf"
EVIDENCE_DIR = ROOT / "docs" / "evidencias"


def styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    base.add(
        ParagraphStyle(
            name="CoverTitle",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=25,
            leading=30,
            textColor=colors.HexColor("#0f172a"),
            alignment=TA_CENTER,
            spaceAfter=18,
        )
    )
    base.add(
        ParagraphStyle(
            name="Subtitle",
            parent=base["BodyText"],
            fontSize=12,
            leading=16,
            textColor=colors.HexColor("#475569"),
            alignment=TA_CENTER,
            spaceAfter=12,
        )
    )
    base.add(
        ParagraphStyle(
            name="Section",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=20,
            textColor=colors.HexColor("#1d4ed8"),
            spaceBefore=14,
            spaceAfter=8,
        )
    )
    base.add(
        ParagraphStyle(
            name="Body",
            parent=base["BodyText"],
            fontSize=9.5,
            leading=13,
            spaceAfter=6,
        )
    )
    base.add(
        ParagraphStyle(
            name="Small",
            parent=base["BodyText"],
            fontSize=8.2,
            leading=10,
            textColor=colors.HexColor("#475569"),
        )
    )
    base.add(
        ParagraphStyle(
            name="Callout",
            parent=base["BodyText"],
            fontSize=9.5,
            leading=13,
            textColor=colors.HexColor("#0f172a"),
            backColor=colors.HexColor("#eff6ff"),
            borderColor=colors.HexColor("#bfdbfe"),
            borderWidth=0.6,
            borderPadding=8,
            spaceBefore=6,
            spaceAfter=8,
        )
    )
    return base


def bullets(items: list[str], style: ParagraphStyle) -> ListFlowable:
    return ListFlowable(
        [ListItem(Paragraph(item, style), leftIndent=8) for item in items],
        bulletType="bullet",
        leftIndent=16,
        bulletFontSize=7,
    )


def table(data: list[list[str]], col_widths: list[float], style: ParagraphStyle) -> Table:
    rows = [[Paragraph(str(cell), style) for cell in row] for row in data]
    tbl = Table(rows, colWidths=col_widths, hAlign="LEFT")
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dbeafe")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#cbd5e1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return tbl


def box(d: Drawing, x: int, y: int, w: int, h: int, label: str, fill: str = "#eff6ff") -> None:
    d.add(Rect(x, y, w, h, fillColor=colors.HexColor(fill), strokeColor=colors.HexColor("#2563eb"), strokeWidth=1))
    d.add(String(x + w / 2, y + h / 2 - 4, label, textAnchor="middle", fontName="Helvetica-Bold", fontSize=8))


def arrow(d: Drawing, x1: int, y1: int, x2: int, y2: int) -> None:
    d.add(Line(x1, y1, x2, y2, strokeColor=colors.HexColor("#475569"), strokeWidth=1))
    size = 5
    if x2 >= x1:
        d.add(Polygon([x2, y2, x2 - size, y2 + size / 2, x2 - size, y2 - size / 2], fillColor=colors.HexColor("#475569")))
    else:
        d.add(Polygon([x2, y2, x2 + size, y2 + size / 2, x2 + size, y2 - size / 2], fillColor=colors.HexColor("#475569")))


def architecture_diagram() -> Drawing:
    d = Drawing(480, 245)
    box(d, 20, 180, 100, 36, "React TS")
    box(d, 190, 180, 100, 36, "FastAPI")
    box(d, 360, 180, 100, 36, "Swagger JWT")
    box(d, 20, 95, 100, 36, "PostgreSQL")
    box(d, 135, 95, 100, 36, "Redis")
    box(d, 250, 95, 100, 36, "Supabase/R2/S3")
    box(d, 365, 95, 95, 36, "Oracle/SQL Server")
    box(d, 95, 20, 100, 36, "Prometheus")
    box(d, 285, 20, 100, 36, "Grafana")
    arrow(d, 120, 198, 190, 198)
    arrow(d, 290, 198, 360, 198)
    arrow(d, 230, 180, 70, 131)
    arrow(d, 240, 180, 185, 131)
    arrow(d, 250, 180, 300, 131)
    arrow(d, 265, 180, 410, 131)
    arrow(d, 240, 180, 145, 56)
    arrow(d, 195, 38, 285, 38)
    d.add(String(240, 232, "Arquitectura general DataOps Control Center", textAnchor="middle", fontName="Helvetica-Bold", fontSize=11))
    return d


def use_case_diagram() -> Drawing:
    d = Drawing(480, 210)
    box(d, 20, 85, 80, 42, "DBA", "#f8fafc")
    box(d, 200, 150, 150, 28, "Registrar motores")
    box(d, 200, 115, 150, 28, "Analizar consultas")
    box(d, 200, 80, 150, 28, "Backups y restore")
    box(d, 200, 45, 150, 28, "Alertas y monitoreo")
    box(d, 200, 10, 150, 28, "BI y observabilidad")
    for y in [164, 129, 94, 59, 24]:
        arrow(d, 100, 106, 200, y)
    d.add(String(240, 195, "Diagrama de casos de uso", textAnchor="middle", fontName="Helvetica-Bold", fontSize=11))
    return d


def backup_sequence_diagram() -> Drawing:
    d = Drawing(480, 210)
    labels = ["Usuario", "Frontend", "Backend", "Backup", "Supabase"]
    xs = [30, 130, 230, 330, 430]
    for x, label in zip(xs, labels):
        box(d, x - 38, 160, 76, 28, label, "#f8fafc")
        d.add(Line(x, 30, x, 160, strokeColor=colors.HexColor("#cbd5e1"), strokeWidth=0.8))
    steps = [
        (30, 130, 62, "clic FULL"),
        (130, 230, 122, "POST /backups/full"),
        (230, 330, 102, "crea archivo + SHA256"),
        (230, 430, 82, "POST Storage API"),
        (430, 230, 62, "supabase://..."),
        (230, 130, 42, "respuesta"),
    ]
    for x1, x2, y, label in steps:
        arrow(d, x1, y, x2, y)
        d.add(String((x1 + x2) / 2, y + 5, label, textAnchor="middle", fontSize=7))
    d.add(String(240, 195, "Secuencia de backup y replicacion a nube", textAnchor="middle", fontName="Helvetica-Bold", fontSize=11))
    return d


def data_model_diagram() -> Drawing:
    d = Drawing(480, 225)
    tables = [
        (20, 155, "users", "id, email, password_hash"),
        (180, 155, "connections", "id, engine, host, encrypted_password"),
        (340, 155, "db_metrics", "cpu, memory, disk, locks"),
        (20, 80, "query_logs", "duration_ms, classification"),
        (180, 80, "backup_history", "type, sha256, remote_url"),
        (340, 80, "alert_logs", "severity, condition, status"),
        (180, 10, "restore_history", "backup_id, rpo, rto"),
    ]
    for x, y, name, fields in tables:
        box(d, x, y, 120, 34, name)
        d.add(String(x + 60, y + 7, fields, textAnchor="middle", fontSize=6.5))
    arrow(d, 240, 155, 400, 172)
    arrow(d, 240, 155, 80, 97)
    arrow(d, 240, 155, 240, 114)
    arrow(d, 240, 80, 240, 44)
    arrow(d, 240, 155, 400, 97)
    d.add(String(240, 210, "Modelo de datos principal", textAnchor="middle", fontName="Helvetica-Bold", fontSize=11))
    return d


def add_image(path: Path, width: float = 6.6 * inch) -> list:
    if not path.exists():
        return []
    img = Image(str(path))
    ratio = img.imageHeight / float(img.imageWidth)
    img.drawWidth = width
    img.drawHeight = width * ratio
    return [img, Spacer(1, 8)]


def build() -> None:
    st = styles()
    story = []

    story.extend(
        [
            Spacer(1, 1.2 * inch),
            Paragraph("DataOps Control Center", st["CoverTitle"]),
            Paragraph("Documento tecnico final del proyecto universitario", st["Subtitle"]),
            Paragraph(f"Fecha: {date.today().isoformat()}", st["Subtitle"]),
            Spacer(1, 0.45 * inch),
            Paragraph(
                "Sistema empresarial para gestion, monitoreo, backup, recuperacion, replicacion, cache, alertas, observabilidad y BI de bases de datos.",
                st["Callout"],
            ),
            PageBreak(),
        ]
    )

    story.append(Paragraph("1. Descripcion del problema", st["Section"]))
    story.append(
        Paragraph(
            "Las organizaciones que operan bases de datos empresariales necesitan una vista centralizada para detectar fallos, controlar consultas lentas, ejecutar respaldos, validar recuperacion y observar indicadores tecnicos. Sin una plataforma integrada, el DBA debe alternar entre herramientas aisladas, lo que aumenta el tiempo de diagnostico y el riesgo de perdida de datos.",
            st["Body"],
        )
    )
    story.append(Paragraph("Problema que resuelve", st["Section"]))
    story.append(
        bullets(
            [
                "Falta de monitoreo unificado para motores PostgreSQL, Oracle y SQL Server.",
                "Dificultad para demostrar evidencia de backup, integridad SHA256 y restauracion.",
                "Poca visibilidad de alertas, replicacion, cache y rendimiento desde una sola consola.",
                "Necesidad academica de un proyecto ejecutable y defendible en vivo.",
            ],
            st["Body"],
        )
    )

    story.append(Paragraph("2. Alcance del MVP", st["Section"]))
    story.append(
        bullets(
            [
                "Frontend React + TypeScript con panel operativo en espanol.",
                "Backend FastAPI con autenticacion JWT, Swagger y API modular.",
                "Base PostgreSQL incluida en Docker; conectores extensibles para Oracle y SQL Server.",
                "Redis para cache, Prometheus y Grafana para observabilidad.",
                "Modulo de backups FULL, DIFF e INC con restauracion, hash y destino nube/local.",
                "Replicacion a Supabase Storage como nube gratuita y modo local auditable si no hay clave.",
            ],
            st["Body"],
        )
    )

    story.append(Paragraph("3. Requerimientos funcionales", st["Section"]))
    story.append(
        table(
            [
                ["Codigo", "Requerimiento", "Evidencia"],
                ["RF-01", "Autenticacion JWT de usuarios administradores.", "Login en frontend y Swagger protegido."],
                ["RF-02", "Registro de motores PostgreSQL, Oracle y SQL Server.", "Formulario Registrar motor real y boton Probar."],
                ["RF-03", "Health check y metricas de CPU, memoria, disco, conexiones y deadlocks.", "KPIs y grafica de salud."],
                ["RF-04", "Analisis y optimizacion de consultas lentas.", "Botones Analizar consulta lenta y Optimizar consulta."],
                ["RF-05", "Backups FULL, DIFF, INC, integridad y restauracion.", "Panel Respaldos y SLA."],
                ["RF-06", "Replicacion a nube.", "Ruta supabase://dataops-backups/..."],
                ["RF-07", "Alertas operativas.", "Motor de alertas con severidad y estado."],
                ["RF-08", "Observabilidad.", "Prometheus y Grafana."],
                ["RF-09", "BI.", "Dataset y vistas para Power BI."],
            ],
            [55, 250, 150],
            st["Small"],
        )
    )

    story.append(Paragraph("4. Requerimientos no funcionales", st["Section"]))
    story.append(
        bullets(
            [
                "Seguridad: contrasenas cifradas, JWT y bucket privado en Supabase.",
                "Portabilidad: ejecucion con docker compose up --build.",
                "Observabilidad: endpoint /metrics consumido por Prometheus.",
                "Escalabilidad: arquitectura por servicios desacoplados.",
                "Mantenibilidad: backend organizado por routers, servicios y conectores.",
                "Auditabilidad: historial de backups, hashes SHA256, RPO/RTO y rutas remotas.",
            ],
            st["Body"],
        )
    )

    story.append(PageBreak())
    story.append(Paragraph("5. Arquitectura y diagramas", st["Section"]))
    story.append(Paragraph("La arquitectura separa presentacion, API, persistencia, cache, observabilidad y almacenamiento externo. Esta decision facilita pruebas, despliegue y defensa tecnica.", st["Body"]))
    story.append(architecture_diagram())
    story.append(Spacer(1, 8))
    story.append(use_case_diagram())
    story.append(Spacer(1, 8))
    story.append(backup_sequence_diagram())
    story.append(Spacer(1, 8))
    story.append(data_model_diagram())

    story.append(PageBreak())
    story.append(Paragraph("6. Stack tecnologico", st["Section"]))
    story.append(
        table(
            [
                ["Capa", "Tecnologia"],
                ["Frontend", "React, TypeScript, Vite, Recharts, Lucide Icons"],
                ["Backend", "FastAPI, SQLAlchemy, JWT, Fernet, bcrypt"],
                ["Base de datos", "PostgreSQL; conectores Oracle y SQL Server"],
                ["Cache", "Redis"],
                ["Observabilidad", "Prometheus, Grafana"],
                ["Infraestructura", "Docker Compose"],
                ["Nube", "Supabase Storage; compatible con estrategia S3/R2"],
                ["Documentacion", "Swagger/OpenAPI, README, guias tecnicas"],
            ],
            [120, 335],
            st["Small"],
        )
    )

    story.append(Paragraph("7. Modelo de datos y entidades", st["Section"]))
    story.append(
        bullets(
            [
                "users: usuarios administradores con credenciales seguras.",
                "connections: motores registrados y credenciales cifradas.",
                "db_metrics: metricas historicas de salud.",
                "query_logs: consultas lentas y optimizaciones.",
                "backup_history: backups con tipo, hash, ruta local/remota, RPO y RTO.",
                "restore_history: eventos de restauracion.",
                "replication_status: escenarios de lag y estado.",
                "alert_logs: alertas generadas por reglas.",
            ],
            st["Body"],
        )
    )

    story.append(Paragraph("8. Decisiones tecnicas y trade-offs", st["Section"]))
    story.append(
        table(
            [
                ["Decision", "Justificacion", "Trade-off"],
                ["Docker Compose", "Permite levantar todo el ecosistema localmente.", "No reemplaza un despliegue Kubernetes productivo."],
                ["PostgreSQL incluido", "Garantiza demo ejecutable sin licencias externas.", "Oracle/SQL Server dependen de servicios locales externos."],
                ["Supabase Storage", "Nube gratuita y facil para evidenciar backups.", "Limite free de archivos; no es igual a S3 empresarial."],
                ["Backups DIFF/INC auditables", "Permite demostrar cadena de recuperacion.", "En produccion se integrarian RMAN o SQL Server Backup."],
                ["Prometheus/Grafana", "Observabilidad estandar.", "Requiere interpretar metricas tecnicas."],
            ],
            [105, 185, 165],
            st["Small"],
        )
    )

    story.append(PageBreak())
    story.append(Paragraph("9. Evidencia visual del sistema", st["Section"]))
    story.append(Paragraph("Capturas tomadas del sistema ejecutandose localmente.", st["Body"]))
    for title, filename in [
        ("Panel principal DataOps", "dataops-dashboard.png"),
        ("Modulo de respaldos con evidencia de nube", "dataops-respaldos-nube.png"),
        ("Swagger / documentacion API", "swagger.png"),
    ]:
        elements = [Paragraph(title, st["Body"])] + add_image(EVIDENCE_DIR / filename)
        story.append(KeepTogether(elements))

    story.append(PageBreak())
    story.append(Paragraph("10. Instrucciones de ejecucion local", st["Section"]))
    story.append(
        Paragraph(
            "Desde la carpeta C:\\Users\\USUARIO\\Documents\\fernando\\DataOps-Control-Center-FINAL ejecutar:",
            st["Body"],
        )
    )
    story.append(Paragraph("<font name='Courier'>docker compose up --build</font>", st["Callout"]))
    story.append(
        table(
            [
                ["Servicio", "URL / Credencial"],
                ["Frontend", "http://localhost:3000"],
                ["Backend", "http://localhost:8000"],
                ["Swagger", "http://localhost:8000/docs"],
                ["Prometheus", "http://localhost:9090"],
                ["Grafana", "http://localhost:3001 - admin/admin"],
                ["DataOps", "admin@dataops.com / Admin123!"],
            ],
            [120, 335],
            st["Small"],
        )
    )

    story.append(Paragraph("11. Conclusiones", st["Section"]))
    story.append(
        Paragraph(
            "DataOps Control Center cumple el objetivo de presentar una plataforma centralizada para administracion y recuperacion de bases empresariales. El MVP integra monitoreo, conectores, backups, restauracion, nube, cache, alertas, Swagger, Prometheus, Grafana y BI, con una arquitectura ejecutable y defendible en vivo.",
            st["Body"],
        )
    )

    doc = SimpleDocTemplate(
        str(TARGET),
        pagesize=letter,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
        title="DataOps Control Center - Documento Final",
    )
    doc.build(story)
    print(TARGET)


if __name__ == "__main__":
    build()
