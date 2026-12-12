"""Reporte tipo consultoria en PDF con interpretacion, rezagos, grafico y nota tecnica."""

from fpdf import FPDF


def _limpiar_texto_pdf(texto: str) -> str:
    """Normaliza caracteres especiales para fuentes estandar del PDF."""
    reemplazos = {
        "–": "-",
        "—": "-",
        "•": "*",
        "·": "-",
        "“": '"',
        "”": '"',
        "’": "'",
    }
    for orig, dest in reemplazos.items():
        texto = texto.replace(orig, dest)
    limpio = texto.encode("latin-1", errors="replace").decode("latin-1")
    palabras = []
    for token in limpio.split(" "):
        if len(token) > 45:
            palabras.extend(token[i : i + 45] for i in range(0, len(token), 45))
        else:
            palabras.append(token)
    return " ".join(palabras)


class RevistaMacroPDF(FPDF):
    """PDF editorial / consultoria para seguimiento macroeconomico del BCRP."""

    def __init__(self, titulo_grupo: str, fecha_consulta: str):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.set_margins(left=15, top=15, right=15)
        self.titulo_grupo = _limpiar_texto_pdf(titulo_grupo)
        self.fecha_consulta = _limpiar_texto_pdf(fecha_consulta)
        self.set_auto_page_break(auto=True, margin=15)

    def header(self):
        self.set_x(self.l_margin)
        self.set_font("Helvetica", "B", 8.5)
        self.set_text_color(100, 116, 139)
        self.cell(
            self.epw,
            5,
            f"NOTA DE COYUNTURA MACROECONOMICA | FUENTE: BCRPData API | CONSULTA: {self.fecha_consulta}",
            ln=True,
        )
        self.set_draw_color(203, 213, 225)
        self.line(self.l_margin, self.get_y(), self.l_margin + self.epw, self.get_y())
        self.ln(3)

    def footer(self):
        self.set_y(-10)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 130, 145)
        self.cell(0, 6, f"Pagina {self.page_no()}", align="C")


def _escribir(pdf: RevistaMacroPDF, texto: str, h: float = 4.6) -> None:
    """Escribe un bloque de texto dentro del ancho util de pagina."""
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(pdf.epw, h, _limpiar_texto_pdf(texto))


def _titulo_seccion(pdf: RevistaMacroPDF, titulo: str) -> None:
    """Dibuja un encabezado de seccion sobrio estilo revista."""
    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.set_text_color(15, 41, 74)
    _escribir(pdf, titulo, h=6.0)
    pdf.set_draw_color(15, 41, 74)
    pdf.line(pdf.l_margin, pdf.get_y(), pdf.l_margin + pdf.epw, pdf.get_y())
    pdf.ln(2)


def generar_reporte_pdf(
    ruta_pdf: str,
    titulo_grupo: str,
    fecha_consulta: str,
    cobertura_simple: str,
    filas_resumen: list[dict],
    cruces: list[str],
    notas_metodologicas: list[str],
    rezagos: list[str] | None = None,
    ruta_grafico: str | None = None,
) -> None:
    """Genera el PDF estructurado como nota de consultoria / revista."""
    pdf = RevistaMacroPDF(titulo_grupo=titulo_grupo, fecha_consulta=fecha_consulta)
    pdf.add_page()

    # Titular principal y bajada de cobertura
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(15, 23, 42)
    _escribir(pdf, titulo_grupo, h=7.0)

    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(71, 85, 105)
    _escribir(pdf, f"Cobertura temporal: {cobertura_simple}", h=5.0)

    # 1. Interpretacion economica y cruces
    _titulo_seccion(pdf, "1. Interpretacion Economica y Cruces de Coyuntura")
    pdf.set_font("Helvetica", "", 9.0)
    pdf.set_text_color(30, 41, 59)
    for idx, cruce in enumerate(cruces, start=1):
        _escribir(pdf, f"{idx}. {cruce}", h=4.8)
        pdf.ln(1)

    # 2. Panorama numerico, contexto historico y lectura por indicador
    _titulo_seccion(pdf, "2. Panorama Numerico e Interpretacion por Indicador")
    for fila in filas_resumen:
        cabecera = (
            f"{fila['indicador']} ({fila['ultimo_mes_disponible']} | {fila['estado_frescura']}): "
            f"{fila['valor_actual']} {fila['unidad']} "
            f"[previo: {fila['valor_anterior']} | var: {fila['variacion']:+.2f} | {fila['direccion']}]"
        )
        pdf.set_font("Helvetica", "B", 8.7)
        pdf.set_text_color(15, 41, 74)
        _escribir(pdf, cabecera, h=4.7)

        extras = []
        if fila.get("percentil_hist") is not None and fila.get("z_score") is not None:
            extras.append(f"Percentil hist.: p{fila['percentil_hist']:.1f} (Z={fila['z_score']:+.2f})")
        if fila.get("ma_3m") is not None and fila.get("ma_12m") is not None:
            extras.append(f"MA(3m): {fila['ma_3m']:.2f} | MA(12m): {fila['ma_12m']:.2f}")
        if fila.get("ytd_pct") is not None:
            extras.append(f"YTD: {fila['ytd_pct']:+.2f}%")

        if extras:
            pdf.set_font("Helvetica", "I", 8.0)
            pdf.set_text_color(71, 85, 105)
            _escribir(pdf, "Metricas: " + "  ·  ".join(extras), h=4.2)

        pdf.set_font("Helvetica", "", 8.5)
        pdf.set_text_color(51, 65, 85)
        _escribir(pdf, fila["interpretacion_economica"], h=4.5)
        pdf.ln(1.5)

    # 3. Dinamica de rezagos y asociaciones historicas
    if rezagos:
        _titulo_seccion(pdf, "3. Dinamica de Rezagos y Asociaciones Historicas")
        pdf.set_font("Helvetica", "", 8.6)
        pdf.set_text_color(30, 41, 59)
        for idx, item in enumerate(rezagos, start=1):
            _escribir(pdf, f"{idx}. {item}", h=4.6)
            pdf.ln(0.8)

    # 4. Grafico en pagina dedicada
    if ruta_grafico:
        pdf.add_page()
        _titulo_seccion(pdf, "4. Evolucion Historica del Grupo")
        pdf.image(ruta_grafico, x=pdf.l_margin, w=pdf.epw)

    # 5. Nota metodologica y criterios de revision al cierre
    _titulo_seccion(pdf, "5. Nota Metodologica y Criterios de Revision")
    pdf.set_font("Helvetica", "", 8.4)
    pdf.set_text_color(71, 85, 105)
    for nota in notas_metodologicas:
        _escribir(pdf, f"- {nota}", h=4.5)
        pdf.ln(0.8)

    pdf.output(ruta_pdf)