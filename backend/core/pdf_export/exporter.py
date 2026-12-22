from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from backend.core.composition.composer import MangaComposition


class PDFExporter:
    def export(self, composition: MangaComposition, destination: str | Path) -> Path:
        path = Path(destination)
        path.parent.mkdir(parents=True, exist_ok=True)
        pdf = canvas.Canvas(str(path), pagesize=A4)
        width, height = A4

        for page in composition.pages:
            pdf.setTitle(composition.title)
            pdf.setFont("Helvetica-Bold", 18)
            pdf.drawString(40, height - 45, composition.title[:120])
            pdf.setFont("Helvetica", 9)
            pdf.drawRightString(width - 40, height - 45, f"Page {page.number}")

            available_top = height - 75
            panel_height = 175
            gap = 12
            for index, panel in enumerate(page.panels):
                y_top = available_top - index * (panel_height + gap)
                if y_top - panel_height < 35:
                    break
                pdf.setStrokeColor(HexColor("#222222"))
                pdf.setLineWidth(1)
                pdf.rect(40, y_top - panel_height, width - 80, panel_height)
                pdf.setFont("Helvetica-Bold", 11)
                pdf.drawString(52, y_top - 18, panel.scene[:70])
                pdf.setFillColor(HexColor("#f4f1ea"))
                pdf.rect(52, y_top - 112, width - 104, 78, fill=1, stroke=0)
                pdf.setFillColor(HexColor("#222222"))
                pdf.setFont("Helvetica", 9)
                lines = self._wrap(panel.narration, 90)
                text = pdf.beginText(58, y_top - 125)
                text.setFont("Helvetica", 9)
                text.setLeading(11)
                for line in lines[:5]:
                    text.textLine(line)
                pdf.drawText(text)
                pdf.setFont("Helvetica", 7)
                pdf.drawString(
                    52,
                    y_top - panel_height + 12,
                    f"Sources : {', '.join(reference.id for reference in panel.references)}",
                )
            pdf.showPage()

        if not composition.pages:
            pdf.setFont("Helvetica-Bold", 18)
            pdf.drawString(40, height - 45, composition.title[:120])
            pdf.showPage()
        pdf.save()
        return path

    @staticmethod
    def _wrap(text: str, characters: int) -> list[str]:
        words = text.split()
        lines: list[str] = []
        current = ""
        for word in words:
            candidate = word if not current else f"{current} {word}"
            if len(candidate) > characters and current:
                lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)
        return lines
