from __future__ import annotations

from pathlib import Path
import re

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "informe-tecnico.md"
TARGET = ROOT / "docs" / "DataOps-Control-Center-Informe-Tecnico.pdf"


def clean_markdown(line: str) -> str:
    line = re.sub(r"`([^`]+)`", r"\1", line)
    line = line.replace("|", " | ")
    return line.strip()


def main() -> None:
    styles = getSampleStyleSheet()
    story = []

    for raw in SOURCE.read_text(encoding="utf-8").splitlines():
        line = clean_markdown(raw)
        if not line:
            story.append(Spacer(1, 8))
            continue
        if line.startswith("# "):
            story.append(Paragraph(line[2:], styles["Title"]))
        elif line.startswith("## "):
            story.append(Paragraph(line[3:], styles["Heading2"]))
        elif line.startswith("- "):
            story.append(Paragraph(f"• {line[2:]}", styles["BodyText"]))
        elif line.startswith("|"):
            story.append(Paragraph(line, styles["Code"]))
        else:
            story.append(Paragraph(line, styles["BodyText"]))
        story.append(Spacer(1, 4))

    doc = SimpleDocTemplate(str(TARGET), pagesize=letter, title="DataOps Control Center - Informe Tecnico")
    doc.build(story)
    print(TARGET)


if __name__ == "__main__":
    main()
