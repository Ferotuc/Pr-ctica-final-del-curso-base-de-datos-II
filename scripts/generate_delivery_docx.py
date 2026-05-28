from __future__ import annotations

from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "docs" / "DataOps-Control-Center-Documento-Final.docx"
EVIDENCE_DIR = ROOT / "docs" / "evidencias"
DIAGRAM_DIR = ROOT / "docs" / "diagramas"


def font(size: int = 18, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf",
    ]
    for item in candidates:
        try:
            return ImageFont.truetype(item, size)
        except OSError:
            continue
    return ImageFont.load_default()


def draw_box(draw: ImageDraw.ImageDraw, xy: tuple[int, int, int, int], label: str, fill: str = "#eff6ff") -> None:
    draw.rounded_rectangle(xy, radius=8, fill=fill, outline="#2563eb", width=2)
    x1, y1, x2, y2 = xy
    draw.multiline_text(((x1 + x2) / 2, (y1 + y2) / 2), label, fill="#0f172a", font=font(18, True), anchor="mm", align="center")


def draw_arrow(draw: ImageDraw.ImageDraw, start: tuple[int, int], end: tuple[int, int]) -> None:
    draw.line([start, end], fill="#475569", width=3)
    x1, y1 = start
    x2, y2 = end
    if x2 >= x1:
        points = [(x2, y2), (x2 - 12, y2 - 7), (x2 - 12, y2 + 7)]
    else:
        points = [(x2, y2), (x2 + 12, y2 - 7), (x2 + 12, y2 + 7)]
    draw.polygon(points, fill="#475569")


def make_diagram(name: str, kind: str) -> Path:
    DIAGRAM_DIR.mkdir(parents=True, exist_ok=True)
    path = DIAGRAM_DIR / f"{name}.png"
    img = Image.new("RGB", (1400, 760), "#ffffff")
    draw = ImageDraw.Draw(img)
    draw.text((700, 36), kind, fill="#0f172a", font=font(32, True), anchor="mm")

    if name == "arquitectura":
        boxes = {
            "React TS": (60, 120, 280, 210),
            "FastAPI\nJWT + Swagger": (590, 120, 810, 210),
            "PostgreSQL": (120, 360, 340, 450),
            "Redis": (430, 360, 650, 450),
            "Supabase\nStorage": (740, 360, 960, 450),
            "Oracle / SQL\nServer": (1050, 360, 1270, 450),
            "Prometheus": (340, 590, 560, 680),
            "Grafana": (820, 590, 1040, 680),
        }
        for label, coords in boxes.items():
            draw_box(draw, coords, label)
        for start, end in [
            ((280, 165), (590, 165)),
            ((700, 210), (230, 360)),
            ((700, 210), (540, 360)),
            ((700, 210), (850, 360)),
            ((810, 180), (1130, 360)),
            ((650, 210), (450, 590)),
            ((560, 635), (820, 635)),
        ]:
            draw_arrow(draw, start, end)
    elif name == "casos_uso":
        draw_box(draw, (70, 320, 280, 430), "DBA / Admin", "#f8fafc")
        uses = [
            ("Registrar\nmotores", (560, 120, 860, 200)),
            ("Monitorear\nsalud", (560, 230, 860, 310)),
            ("Analizar\nconsultas", (560, 340, 860, 420)),
            ("Ejecutar backup\ny restore", (560, 450, 860, 530)),
            ("Ver alertas\ny BI", (560, 560, 860, 640)),
        ]
        for label, coords in uses:
            draw_box(draw, coords, label)
            draw_arrow(draw, (280, 375), (coords[0], (coords[1] + coords[3]) // 2))
    elif name == "secuencia_backup":
        actors = ["Usuario", "Frontend", "Backend", "Backup", "Supabase"]
        xs = [120, 420, 700, 980, 1260]
        for x, actor in zip(xs, actors):
            draw_box(draw, (x - 90, 100, x + 90, 170), actor, "#f8fafc")
            draw.line((x, 170, x, 680), fill="#cbd5e1", width=2)
        steps = [
            (120, 420, 240, "Clic FULL"),
            (420, 700, 320, "POST /backups/full"),
            (700, 980, 400, "Archivo + SHA256"),
            (700, 1260, 500, "Upload Storage API"),
            (1260, 700, 600, "supabase://..."),
        ]
        for x1, x2, y, label in steps:
            draw_arrow(draw, (x1, y), (x2, y))
            draw.text(((x1 + x2) / 2, y - 24), label, fill="#0f172a", font=font(17, True), anchor="mm")
    else:
        boxes = [
            ("users", (60, 130, 300, 220)),
            ("connections", (400, 130, 640, 220)),
            ("db_metrics", (740, 130, 980, 220)),
            ("query_logs", (1080, 130, 1320, 220)),
            ("backup_history", (230, 420, 500, 510)),
            ("restore_history", (570, 420, 840, 510)),
            ("alert_logs", (910, 420, 1180, 510)),
        ]
        for label, coords in boxes:
            draw_box(draw, coords, label)
        for start, end in [
            ((520, 220), (365, 420)),
            ((520, 220), (705, 420)),
            ((640, 175), (740, 175)),
            ((640, 175), (1080, 175)),
            ((640, 200), (1045, 420)),
        ]:
            draw_arrow(draw, start, end)

    img.save(path)
    return path


def set_run(run, size: int = 10, bold: bool = False, color: str = "111827") -> None:
    run.font.name = "Arial"
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = RGBColor.from_string(color)


def add_heading(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.style = doc.styles["Heading 1"]
    run = p.add_run(text)
    set_run(run, 16, True, "1d4ed8")


def add_body(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    run = p.add_run(text)
    set_run(run, 10)
    p.paragraph_format.space_after = Pt(6)


def add_bullets(doc: Document, items: list[str]) -> None:
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        run = p.add_run(item)
        set_run(run, 10)


def add_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    tbl = doc.add_table(rows=1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.LEFT
    tbl.style = "Table Grid"
    for idx, header in enumerate(headers):
        cell = tbl.rows[0].cells[idx]
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        run = cell.paragraphs[0].add_run(header)
        set_run(run, 9, True, "0f172a")
    for row in rows:
        cells = tbl.add_row().cells
        for idx, value in enumerate(row):
            cells[idx].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            run = cells[idx].paragraphs[0].add_run(value)
            set_run(run, 8)
    doc.add_paragraph()


def add_picture_if_exists(doc: Document, path: Path, width: float = 6.7) -> None:
    if path.exists():
        doc.add_picture(str(path), width=Inches(width))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        doc.add_paragraph()


def build() -> None:
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.7)
    section.right_margin = Inches(0.7)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("DataOps Control Center")
    set_run(run, 26, True, "0f172a")
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run(subtitle.add_run("Documento tecnico final del proyecto universitario"), 13, False, "475569")
    date_line = doc.add_paragraph()
    date_line.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run(date_line.add_run(f"Fecha: {date.today().isoformat()}"), 11, False, "475569")
    doc.add_paragraph()
    add_body(
        doc,
        "Sistema empresarial para gestion, monitoreo, backup, recuperacion, replicacion, cache, alertas, observabilidad y BI de bases de datos.",
    )
    doc.add_page_break()

    add_heading(doc, "1. Descripcion del problema")
    add_body(
        doc,
        "Las organizaciones que operan bases de datos empresariales necesitan una vista centralizada para detectar fallos, controlar consultas lentas, ejecutar respaldos, validar recuperacion y observar indicadores tecnicos. Sin una plataforma integrada, el DBA debe alternar entre herramientas aisladas, lo que aumenta el tiempo de diagnostico y el riesgo de perdida de datos.",
    )
    add_heading(doc, "2. Alcance del MVP")
    add_bullets(
        doc,
        [
            "Frontend React + TypeScript con panel operativo en espanol.",
            "Backend FastAPI con autenticacion JWT, Swagger y API modular.",
            "Base PostgreSQL incluida en Docker; conectores extensibles para Oracle y SQL Server.",
            "Redis para cache, Prometheus y Grafana para observabilidad.",
            "Backups FULL, DIFF e INC con restauracion, hash y destino nube/local.",
            "Replicacion a Supabase Storage como nube gratuita.",
        ],
    )

    add_heading(doc, "3. Requerimientos funcionales")
    add_table(
        doc,
        ["Codigo", "Requerimiento", "Evidencia"],
        [
            ["RF-01", "Autenticacion JWT de usuarios administradores.", "Login en frontend y Swagger protegido."],
            ["RF-02", "Registro de motores PostgreSQL, Oracle y SQL Server.", "Formulario Registrar motor real y boton Probar."],
            ["RF-03", "Health check y metricas de CPU, memoria, disco y deadlocks.", "KPIs y grafica de salud."],
            ["RF-04", "Analisis y optimizacion de consultas lentas.", "Botones Analizar consulta lenta y Optimizar consulta."],
            ["RF-05", "Backups FULL, DIFF, INC, integridad y restauracion.", "Panel Respaldos y SLA."],
            ["RF-06", "Replicacion a nube.", "Ruta supabase://dataops-backups/..."],
            ["RF-07", "Alertas operativas.", "Motor de alertas con severidad y estado."],
            ["RF-08", "Observabilidad.", "Prometheus y Grafana."],
            ["RF-09", "BI.", "Dataset y vistas para Power BI."],
        ],
    )

    add_heading(doc, "4. Requerimientos no funcionales")
    add_bullets(
        doc,
        [
            "Seguridad: contrasenas cifradas, JWT y bucket privado en Supabase.",
            "Portabilidad: ejecucion con docker compose up --build.",
            "Observabilidad: endpoint /metrics consumido por Prometheus.",
            "Escalabilidad: arquitectura por servicios desacoplados.",
            "Mantenibilidad: backend organizado por routers, servicios y conectores.",
            "Auditabilidad: historial de backups, hashes SHA256, RPO/RTO y rutas remotas.",
        ],
    )

    doc.add_page_break()
    add_heading(doc, "5. Arquitectura y diagramas")
    add_body(doc, "La arquitectura separa presentacion, API, persistencia, cache, observabilidad y almacenamiento externo.")
    diagrams = [
        make_diagram("arquitectura", "Arquitectura general DataOps Control Center"),
        make_diagram("casos_uso", "Diagrama de casos de uso"),
        make_diagram("secuencia_backup", "Secuencia de backup y replicacion a nube"),
        make_diagram("modelo_datos", "Modelo de datos principal"),
    ]
    for diagram in diagrams:
        add_picture_if_exists(doc, diagram, 6.6)

    add_heading(doc, "6. Stack tecnologico")
    add_table(
        doc,
        ["Capa", "Tecnologia"],
        [
            ["Frontend", "React, TypeScript, Vite, Recharts, Lucide Icons"],
            ["Backend", "FastAPI, SQLAlchemy, JWT, Fernet, bcrypt"],
            ["Base de datos", "PostgreSQL; conectores Oracle y SQL Server"],
            ["Cache", "Redis"],
            ["Observabilidad", "Prometheus, Grafana"],
            ["Infraestructura", "Docker Compose"],
            ["Nube", "Supabase Storage; compatible con estrategia S3/R2"],
            ["Documentacion", "Swagger/OpenAPI, README, guias tecnicas"],
        ],
    )

    add_heading(doc, "7. Modelo de datos y entidades")
    add_bullets(
        doc,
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
    )

    add_heading(doc, "8. Decisiones tecnicas y trade-offs")
    add_table(
        doc,
        ["Decision", "Justificacion", "Trade-off"],
        [
            ["Docker Compose", "Permite levantar todo el ecosistema localmente.", "No reemplaza Kubernetes productivo."],
            ["PostgreSQL incluido", "Garantiza demo ejecutable sin licencias externas.", "Oracle/SQL Server dependen de servicios locales externos."],
            ["Supabase Storage", "Nube gratuita y facil para evidenciar backups.", "Limite free por archivo."],
            ["Backups DIFF/INC auditables", "Permite demostrar cadena de recuperacion.", "En produccion se integrarian RMAN o SQL Server Backup."],
            ["Prometheus/Grafana", "Observabilidad estandar.", "Requiere interpretar metricas tecnicas."],
        ],
    )

    doc.add_page_break()
    add_heading(doc, "9. Evidencia visual del sistema")
    add_body(doc, "Capturas tomadas del sistema ejecutandose localmente.")
    for title_text, filename in [
        ("Panel principal DataOps", "dataops-dashboard.png"),
        ("Modulo de respaldos con evidencia de nube", "dataops-respaldos-nube.png"),
        ("Swagger / documentacion API", "swagger.png"),
    ]:
        add_body(doc, title_text)
        add_picture_if_exists(doc, EVIDENCE_DIR / filename, 6.6)

    add_heading(doc, "10. Instrucciones de ejecucion local")
    add_body(doc, "Desde la carpeta C:\\Users\\USUARIO\\Documents\\fernando\\DataOps-Control-Center-FINAL ejecutar:")
    add_body(doc, "docker compose up --build")
    add_table(
        doc,
        ["Servicio", "URL / Credencial"],
        [
            ["Frontend", "http://localhost:3000"],
            ["Backend", "http://localhost:8000"],
            ["Swagger", "http://localhost:8000/docs"],
            ["Prometheus", "http://localhost:9090"],
            ["Grafana", "http://localhost:3001 - admin/admin"],
            ["DataOps", "admin@dataops.com / Admin123!"],
        ],
    )

    add_heading(doc, "11. Conclusiones")
    add_body(
        doc,
        "DataOps Control Center cumple el objetivo de presentar una plataforma centralizada para administracion y recuperacion de bases empresariales. El MVP integra monitoreo, conectores, backups, restauracion, nube, cache, alertas, Swagger, Prometheus, Grafana y BI, con una arquitectura ejecutable y defendible en vivo.",
    )

    doc.core_properties.title = "DataOps Control Center - Documento Final"
    doc.core_properties.subject = "Proyecto universitario"
    doc.save(TARGET)
    print(TARGET)


if __name__ == "__main__":
    build()
