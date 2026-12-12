"""Generacion de graficos limpios con estetica ejecutiva y rango meta oficial."""

from datetime import datetime
import matplotlib.pyplot as plt
import pandas as pd

RESUMEN_SIMPLE_POR_GRUPO = {
    "monetario_inflacion": (
        "En simple: compara la tasa guia del BCRP con la subida de precios en 12 meses y lo "
        "que esperan los agentes. Cuando precios o expectativas pasan del 3%, suele haber cautela."
    ),
    "crecimiento_expectativas": (
        "En simple: muestra si la produccion y el gasto interno avanzan y que esperan las "
        "empresas y analistas hacia adelante (por encima de 50 pts suele reflejar optimismo)."
    ),
    "tipo_cambio": (
        "En simple: contrasta el tipo de cambio de venta promedio del mes con lo que se espera "
        "a 12 meses para ver si se anticipan subidas o bajas en el sol."
    ),
    "comercio_internacional": (
        "En simple: muestra cuanto entra y sale en comercio de bienes (exportaciones vs. "
        "importaciones) y como evolucionan los precios relativos de exportacion frente a importacion."
    ),
    "financiero_reservas": (
        "En simple: muestra el respaldo de reservas internacionales en dolares y como se "
        "mueven las tasas promedio de prestamos y ahorros en soles."
    ),
    "todo": (
        "En simple: resume en tres miradas clave como van los precios y la tasa guia, el "
        "crecimiento y las expectativas, y el comercio externo / tipo de cambio en el Peru."
    ),
}


def _leyenda_segura(
    ax, loc: str = "upper left", fontsize: float = 8.5, ncol: int = 1
) -> None:
    """Dibuja la leyenda solo si existen artistas etiquetados en el eje."""
    handles, _ = ax.get_legend_handles_labels()
    if handles:
        ax.legend(loc=loc, frameon=False, fontsize=fontsize, ncol=ncol)


def _agregar_banda_meta_historica(
    ax, fecha_min: pd.Timestamp, fecha_max: pd.Timestamp
) -> None:
    """Dibuja el rango meta oficial del BCRP (2002-2007: 1.5%-3.5%; >=2007: 1.0%-3.0%)."""
    inicio_2002 = pd.Timestamp("2002-01-01")
    inicio_2007 = pd.Timestamp("2007-02-01")

    if fecha_max >= inicio_2002:
        fin_tramo_1 = min(fecha_max, inicio_2007)
        if max(fecha_min, inicio_2002) < fin_tramo_1:
            ax.fill_between(
                [max(fecha_min, inicio_2002), fin_tramo_1],
                1.5,
                3.5,
                color="#e2e8f0",
                alpha=0.55,
                label="Rango meta 2002-2007 (1.5%-3.5%)",
            )

    if fecha_max >= inicio_2007:
        ini_tramo_2 = max(fecha_min, inicio_2007)
        if ini_tramo_2 < fecha_max:
            ax.fill_between(
                [ini_tramo_2, fecha_max],
                1.0,
                3.0,
                color="#dcfce7",
                alpha=0.55,
                label="Rango meta desde 2007 (1.0%-3.0%)",
            )


def _limpiar_ejes(ax, fecha_min: pd.Timestamp, fecha_max: pd.Timestamp) -> None:
    """Aplica estilo limpio, sin bordes superiores/derechos y con margen ajustado."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#94a3b8")
    ax.spines["bottom"].set_color("#94a3b8")
    ax.tick_params(axis="both", colors="#334155", labelsize=9)
    margen = pd.Timedelta(days=90)
    ax.set_xlim(fecha_min - margen, fecha_max + margen)
    ax.grid(True, linestyle="--", linewidth=0.6, color="#cbd5e1", alpha=0.7)


def generar_grafico_limpio(
    df_consolidado: pd.DataFrame,
    grupo_clave: str,
    titulo_grupo: str,
    cobertura_simple: str,
    ruta_salida: str,
) -> None:
    """Genera un grafico limpio separado por paneles con pie simple para todo publico."""
    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    fecha_consulta = datetime.now().strftime("%d/%m/%Y %H:%M")

    cols_datos = [c for c in df_consolidado.columns if c != "fecha"]
    df_plot = df_consolidado.dropna(how="all", subset=cols_datos)
    fecha_min = df_plot["fecha"].min()
    fecha_max = df_plot["fecha"].max()

    if grupo_clave == "monetario_inflacion":
        _, (ax1, ax2) = plt.subplots(2, 1, figsize=(11.5, 6.8), sharex=True)
        if "tasa_referencia" in df_plot.columns:
            s = df_plot[["fecha", "tasa_referencia"]].dropna()
            ax1.plot(
                s["fecha"], s["tasa_referencia"],
                label="Tasa de referencia BCRP (%)", color="#0f294a", linewidth=2.2
            )
        ax1.set_ylabel("Tasa ref. (%)", fontsize=9.5, color="#1e293b")
        _leyenda_segura(ax1, loc="upper left", fontsize=8.8)
        _limpiar_ejes(ax1, fecha_min, fecha_max)

        if "inflacion_12m" in df_plot.columns:
            s = df_plot[["fecha", "inflacion_12m"]].dropna()
            ax2.plot(
                s["fecha"], s["inflacion_12m"],
                label="IPC 12 meses (%)", color="#b91c1c", linewidth=1.9
            )
        if "exp_inflacion_12m" in df_plot.columns:
            s = df_plot[["fecha", "exp_inflacion_12m"]].dropna()
            ax2.plot(
                s["fecha"], s["exp_inflacion_12m"],
                label="Expectativa inflacion 12m (%)", color="#15803d",
                linestyle="--", linewidth=1.8
            )
        _agregar_banda_meta_historica(ax2, fecha_min, fecha_max)
        ax2.set_ylabel("Inflacion (%)", fontsize=9.5, color="#1e293b")
        _leyenda_segura(ax2, loc="upper left", fontsize=8.5, ncol=2)
        _limpiar_ejes(ax2, fecha_min, fecha_max)

    elif grupo_clave == "crecimiento_expectativas":
        _, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(11.5, 8.2), sharex=True)
        for col, etiqueta, estilo, color in [
            ("pbi_var_12m", "PBI global var. 12m (%)", "-", "#0f294a"),
            ("demanda_interna_12m", "Demanda interna 12m (%)", "--", "#d97706"),
        ]:
            if col in df_plot.columns:
                s = df_plot[["fecha", col]].dropna()
                ax1.plot(
                    s["fecha"], s[col], label=etiqueta,
                    linestyle=estilo, color=color, linewidth=1.9
                )
        ax1.axhline(0, color="#64748b", linewidth=0.9)
        ax1.set_ylabel("Var. 12m (%)", fontsize=9.5, color="#1e293b")
        _leyenda_segura(ax1, loc="upper left", fontsize=8.5)
        _limpiar_ejes(ax1, fecha_min, fecha_max)

        for col, etiqueta, estilo, color in [
            ("pbi_desest_mensual", "PBI desest. mensual (%)", "-", "#0284c7"),
            ("exp_pbi_12m", "Expectativa PBI 12m (%)", "--", "#15803d"),
        ]:
            if col in df_plot.columns:
                s = df_plot[["fecha", col]].dropna()
                ax2.plot(
                    s["fecha"], s[col], label=etiqueta,
                    linestyle=estilo, color=color, linewidth=1.8
                )
        ax2.axhline(0, color="#64748b", linewidth=0.9)
        ax2.set_ylabel("Ritmo / Exp. (%)", fontsize=9.5, color="#1e293b")
        _leyenda_segura(ax2, loc="upper left", fontsize=8.5)
        _limpiar_ejes(ax2, fecha_min, fecha_max)

        if "exp_economia_3m" in df_plot.columns:
            s = df_plot[["fecha", "exp_economia_3m"]].dropna()
            ax3.plot(
                s["fecha"], s["exp_economia_3m"],
                label="Expectativa economia 3m (pts)", color="#6d28d9", linewidth=2.0
            )
            ax3.axhline(
                50, color="#b91c1c", linestyle="--",
                linewidth=1.0, label="Umbral neutral (50 pts)"
            )
        ax3.set_ylabel("Confianza (pts)", fontsize=9.5, color="#1e293b")
        _leyenda_segura(ax3, loc="upper left", fontsize=8.5)
        _limpiar_ejes(ax3, fecha_min, fecha_max)

    elif grupo_clave == "tipo_cambio":
        _, (ax1, ax2) = plt.subplots(2, 1, figsize=(11.5, 6.8), sharex=True)
        if "tipo_cambio_venta" in df_plot.columns:
            s = df_plot[["fecha", "tipo_cambio_venta"]].dropna()
            ax1.plot(
                s["fecha"], s["tipo_cambio_venta"],
                label="TC interbancario venta promedio (S/ por US$)",
                color="#0f294a", linewidth=2.0
            )
        ax1.set_ylabel("Venta prom. (S/)", fontsize=9.5, color="#1e293b")
        _leyenda_segura(ax1, loc="upper left", fontsize=8.8)
        _limpiar_ejes(ax1, fecha_min, fecha_max)

        if "exp_tc_12m" in df_plot.columns:
            s = df_plot[["fecha", "exp_tc_12m"]].dropna()
            ax2.plot(
                s["fecha"], s["exp_tc_12m"],
                label="Expectativa TC 12m (S/ por US$)", color="#b45309",
                linestyle="--", linewidth=1.9
            )
        ax2.set_ylabel("Exp. 12m (S/)", fontsize=9.5, color="#1e293b")
        _leyenda_segura(ax2, loc="upper left", fontsize=8.8)
        _limpiar_ejes(ax2, fecha_min, fecha_max)

    elif grupo_clave == "comercio_internacional":
        _, (ax1, ax2) = plt.subplots(2, 1, figsize=(11.5, 6.8), sharex=True)
        for col, etiqueta, estilo, color in [
            ("exportaciones_fob_musd", "Exportaciones FOB (mill. US$)", "-", "#0f294a"),
            ("importaciones_fob_musd", "Importaciones FOB (mill. US$)", "--", "#b45309"),
            ("balanza_comercial_musd", "Balanza comercial (mill. US$)", "-.", "#15803d"),
        ]:
            if col in df_plot.columns:
                s = df_plot[["fecha", col]].dropna()
                ax1.plot(
                    s["fecha"], s[col], label=etiqueta,
                    linestyle=estilo, color=color, linewidth=1.8
                )
        ax1.axhline(0, color="#64748b", linewidth=0.8)
        ax1.set_ylabel("Mill. US$", fontsize=9.5, color="#1e293b")
        _leyenda_segura(ax1, loc="upper left", fontsize=8.3, ncol=2)
        _limpiar_ejes(ax1, fecha_min, fecha_max)

        if "terminos_intercambio_var" in df_plot.columns:
            s = df_plot[["fecha", "terminos_intercambio_var"]].dropna()
            ax2.plot(
                s["fecha"], s["terminos_intercambio_var"],
                label="Terminos de intercambio var. (%)", color="#6d28d9", linewidth=1.9
            )
        ax2.axhline(0, color="#64748b", linewidth=0.8)
        ax2.set_ylabel("Var. (%)", fontsize=9.5, color="#1e293b")
        _leyenda_segura(ax2, loc="upper left", fontsize=8.5)
        _limpiar_ejes(ax2, fecha_min, fecha_max)

    elif grupo_clave == "financiero_reservas":
        _, (ax1, ax2) = plt.subplots(2, 1, figsize=(11.5, 6.8), sharex=True)
        if "rin_musd" in df_plot.columns:
            s = df_plot[["fecha", "rin_musd"]].dropna()
            ax1.plot(
                s["fecha"], s["rin_musd"],
                label="Reservas Internacionales Netas - RIN (mill. US$)",
                color="#0f294a", linewidth=2.0
            )
        ax1.set_ylabel("RIN (mill. US$)", fontsize=9.5, color="#1e293b")
        _leyenda_segura(ax1, loc="upper left", fontsize=8.5)
        _limpiar_ejes(ax1, fecha_min, fecha_max)

        for col, etiqueta, estilo, color in [
            ("tamn_porc", "TAMN en soles (%)", "-", "#b91c1c"),
            ("tipmn_porc", "TIPMN en soles (%)", "--", "#15803d"),
        ]:
            if col in df_plot.columns:
                s = df_plot[["fecha", col]].dropna()
                ax2.plot(
                    s["fecha"], s[col], label=etiqueta,
                    linestyle=estilo, color=color, linewidth=1.8
                )
        ax2.set_ylabel("Tasas MN (%)", fontsize=9.5, color="#1e293b")
        _leyenda_segura(ax2, loc="upper left", fontsize=8.5)
        _limpiar_ejes(ax2, fecha_min, fecha_max)

    else:
        _, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(11.5, 8.2), sharex=True)
        if "tasa_referencia" in df_plot.columns:
            s = df_plot[["fecha", "tasa_referencia"]].dropna()
            ax1.plot(
                s["fecha"], s["tasa_referencia"],
                label="Tasa referencia (%)", color="#0f294a", linewidth=2.0
            )
        if "inflacion_12m" in df_plot.columns:
            s = df_plot[["fecha", "inflacion_12m"]].dropna()
            ax1.plot(
                s["fecha"], s["inflacion_12m"],
                label="Inflacion 12m (%)", color="#b91c1c", linestyle="--", linewidth=1.8
            )
        _agregar_banda_meta_historica(ax1, fecha_min, fecha_max)
        ax1.set_ylabel("Monetario (%)", fontsize=9.5, color="#1e293b")
        _leyenda_segura(ax1, loc="upper left", fontsize=8.0, ncol=2)
        _limpiar_ejes(ax1, fecha_min, fecha_max)

        if "pbi_var_12m" in df_plot.columns:
            s = df_plot[["fecha", "pbi_var_12m"]].dropna()
            ax2.plot(
                s["fecha"], s["pbi_var_12m"],
                label="PBI var. 12m (%)", color="#15803d", linewidth=1.9
            )
        if "exp_pbi_12m" in df_plot.columns:
            s = df_plot[["fecha", "exp_pbi_12m"]].dropna()
            ax2.plot(
                s["fecha"], s["exp_pbi_12m"],
                label="Expectativa PBI 12m (%)", color="#0284c7",
                linestyle="--", linewidth=1.8
            )
        ax2.axhline(0, color="#64748b", linewidth=0.8)
        ax2.set_ylabel("Actividad (%)", fontsize=9.5, color="#1e293b")
        _leyenda_segura(ax2, loc="upper left", fontsize=8.5)
        _limpiar_ejes(ax2, fecha_min, fecha_max)

        if "balanza_comercial_musd" in df_plot.columns:
            s = df_plot[["fecha", "balanza_comercial_musd"]].dropna()
            ax3.plot(
                s["fecha"], s["balanza_comercial_musd"],
                label="Balanza comercial (mill. US$)", color="#b45309", linewidth=1.8
            )
        if "tipo_cambio_venta" in df_plot.columns:
            s = df_plot[["fecha", "tipo_cambio_venta"]].dropna()
            ax3_tc = ax3.twinx()
            ax3_tc.spines["top"].set_visible(False)
            ax3_tc.plot(
                s["fecha"], s["tipo_cambio_venta"],
                label="TC venta prom. (S/)", color="#0f294a",
                linestyle="--", linewidth=1.7
            )
            ax3_tc.set_ylabel("TC (S/)", fontsize=9.0, color="#0f294a")
            _leyenda_segura(ax3_tc, loc="upper right", fontsize=8.0)
        ax3.axhline(0, color="#64748b", linewidth=0.8)
        ax3.set_ylabel("Externo (M US$)", fontsize=9.5, color="#1e293b")
        _leyenda_segura(ax3, loc="upper left", fontsize=8.0)
        _limpiar_ejes(ax3, fecha_min, fecha_max)

    fig = plt.gcf()
    fig.suptitle(titulo_grupo, fontsize=13, fontweight="bold", color="#0f172a", y=0.98)

    explicacion_simple = RESUMEN_SIMPLE_POR_GRUPO.get(grupo_clave, "")
    pie_texto = (
        f"{explicacion_simple}\n"
        f"{cobertura_simple}  ·  Fuente: BCRPData (BCRP)  ·  Consultado: {fecha_consulta}"
    )
    fig.text(0.015, 0.01, pie_texto, fontsize=8.2, color="#334155")

    plt.tight_layout(rect=[0.0, 0.055, 1.0, 0.95])
    plt.savefig(ruta_salida, dpi=220)
    plt.close(fig)