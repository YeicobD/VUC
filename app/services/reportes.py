"""
Servicio de reportes - Sistema VUC Fermar.
Exportación de listados a Excel (OpenPyXL) y PDF (fpdf2).
"""
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from fpdf import FPDF

from app.config import REPORTS_DIR, EMPRESA, ESTADOS_LABELS, TIPOS_LABELS
from app.models import Correspondencia

COLUMNAS = [
    ("Radicado", 18),
    ("Tipo", 10),
    ("Fecha", 12),
    ("Hora", 10),
    ("Remitente", 28),
    ("Destinatario", 28),
    ("Asunto", 45),
    ("Folios", 8),
    ("Dependencia", 22),
    ("Estado", 12),
]


def _fila(c: Correspondencia) -> list:
    return [
        c.numero_radicado,
        TIPOS_LABELS.get(c.tipo, c.tipo),
        c.fecha_recepcion.strftime("%Y-%m-%d"),
        c.hora_recepcion.strftime("%H:%M"),
        c.remitente.nombre if c.remitente else "",
        c.destinatario.nombre if c.destinatario else "",
        c.asunto,
        c.num_folios,
        c.dependencia.nombre if c.dependencia else "Sin asignar",
        ESTADOS_LABELS.get(c.estado, c.estado),
    ]


def exportar_excel(registros: list[Correspondencia], nombre: str | None = None) -> Path:
    """Exporta el listado de correspondencia a un archivo Excel."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Correspondencia"

    # Encabezado corporativo
    ws.merge_cells("A1:J1")
    ws["A1"] = f"{EMPRESA['nombre']} - {EMPRESA['sistema']}"
    ws["A1"].font = Font(bold=True, size=14)
    ws.merge_cells("A2:J2")
    ws["A2"] = f"Reporte generado: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    ws["A2"].font = Font(size=10, italic=True)

    # Encabezados de columna
    header_fill = PatternFill("solid", fgColor="1F4E79")
    header_font = Font(bold=True, color="FFFFFF")
    for col, (titulo, ancho) in enumerate(COLUMNAS, start=1):
        celda = ws.cell(row=4, column=col, value=titulo)
        celda.fill = header_fill
        celda.font = header_font
        celda.alignment = Alignment(horizontal="center")
        ws.column_dimensions[get_column_letter(col)].width = ancho

    # Datos
    for fila, registro in enumerate(registros, start=5):
        for col, valor in enumerate(_fila(registro), start=1):
            ws.cell(row=fila, column=col, value=valor)

    ws.freeze_panes = "A5"

    nombre = nombre or f"correspondencia_{datetime.now():%Y%m%d_%H%M%S}.xlsx"
    ruta = REPORTS_DIR / nombre
    wb.save(ruta)
    return ruta


class _ReportePDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 12)
        self.cell(0, 8, f"{EMPRESA['nombre']} - {EMPRESA['sistema']}",
                  new_x="LMARGIN", new_y="NEXT", align="C")
        self.set_font("Helvetica", "I", 8)
        self.cell(0, 5, f"Generado: {datetime.now():%Y-%m-%d %H:%M}",
                  new_x="LMARGIN", new_y="NEXT", align="C")
        self.ln(3)

    def footer(self):
        self.set_y(-12)
        self.set_font("Helvetica", "I", 8)
        self.cell(0, 8, f"Página {self.page_no()}", align="C")


def exportar_pdf(registros: list[Correspondencia], nombre: str | None = None) -> Path:
    """Exporta el listado de correspondencia a PDF (orientación horizontal)."""
    pdf = _ReportePDF(orientation="L", format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    anchos = [30, 18, 20, 14, 45, 45, 60, 12, 22, 20]
    titulos = [t for t, _ in COLUMNAS]

    pdf.set_font("Helvetica", "B", 8)
    pdf.set_fill_color(31, 78, 121)
    pdf.set_text_color(255, 255, 255)
    for ancho, titulo in zip(anchos, titulos):
        pdf.cell(ancho, 7, titulo, border=1, fill=True, align="C")
    pdf.ln()

    pdf.set_font("Helvetica", "", 7)
    pdf.set_text_color(0, 0, 0)
    for i, registro in enumerate(registros):
        fill = i % 2 == 0
        pdf.set_fill_color(240, 244, 248)
        for ancho, valor in zip(anchos, _fila(registro)):
            texto = str(valor)
            if len(texto) > 40:
                texto = texto[:37] + "..."
            pdf.cell(ancho, 6, texto, border=1, fill=fill)
        pdf.ln()

    nombre = nombre or f"correspondencia_{datetime.now():%Y%m%d_%H%M%S}.pdf"
    ruta = REPORTS_DIR / nombre
    pdf.output(str(ruta))
    return ruta
