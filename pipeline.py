"""Pipeline BCRPData con analitica cuantitativa, cruces, Excel, CSV, grafico, PDF y detalle."""

from datetime import datetime
import os
import subprocess
import sys
import pandas as pd
import requests
from analytics import (
    analizar_rezagos_pares,
    calcular_metricas_serie,
    calcular_ytd_serie,
)
from config import GRUPOS_TEMATICOS, PERIODO_FIN, PERIODO_INICIO, SERIES_BCRP
from explain import (
    analizar_cruce_tematico,
    diagnosticar_movimiento,
    obtener_notas_metodologicas,
)
from plots import generar_grafico_limpio
from report_pdf import generar_reporte_pdf

MESES_ES = {
    "Ene": "01", "Feb": "02", "Mar": "03", "Abr": "04",
    "May": "05", "Jun": "06", "Jul": "07", "Ago": "08",
    "Sep": "09", "Oct": "10", "Nov": "11", "Dic": "12",
}


def parsear_fecha_bcrp(periodo_str: str) -> pd.Timestamp:
    """Convierte etiquetas tipo 'Ene.2024' o 'Ene.24' a fecha mensual."""
    partes = periodo_str.replace(".", " ").split()
    mes = MESES_ES.get(partes[0][:3].capitalize(), "01")
    anio = partes[1] if len(partes[1]) == 4 else f"20{partes[1]}"
    return pd.to_datetime(f"{anio}-{mes}-01")


def extraer_serie_bcrp(codigo: str, inicio: str, fin: str) -> pd.DataFrame:
    """Descarga una serie desde la API publica de BCRPData."""
    url = (
        f"https://estadisticas.bcrp.gob.pe/estadisticas/series/api/"
        f"{codigo}/json/{inicio}/{fin}/esp"
    )
    try:
        resp = requests.get(url, timeout=25)
        resp.raise_for_status()
        data = resp.json()
    except (requests.RequestException, ValueError) as exc:
        print(f"  [!] Error en {codigo}: {exc}")
        return pd.DataFrame()

    registros = []
    for item in data.get("periods", []):
        valores = item.get("values", [])
        if not valores or valores[0] in (None, "n.d.", ""):
            continue
        try:
            registros.append({
                "fecha": parsear_fecha_bcrp(item["name"]),
                codigo: float(valores[0]),
            })
        except ValueError:
            continue

    df = pd.DataFrame(registros)
    if not df.empty:
        df = df.sort_values("fecha").drop_duplicates("fecha").reset_index(drop=True)
    return df


def abrir_archivo_windows(ruta_archivo: str) -> None:
    """Abre el archivo generado en el visor predeterminado de Windows."""
    if os.name == "nt" and os.path.exists(ruta_archivo):
        subprocess.Popen(["cmd", "/c", "start", "", ruta_archivo], shell=False)


def _construir_cobertura_simple(meses_maximos: list[str]) -> str:
    """Resume hasta que mes llegan las series en lenguaje claro."""
    meses_unicos = sorted(set(meses_maximos))
    if not meses_unicos:
        return "Sin fecha de cierre"
    if len(meses_unicos) == 1:
        return f"Datos hasta {meses_unicos[0]}"
    return (
        f"Datos hasta {meses_unicos[0]} - {meses_unicos[-1]} "
        "(algunas series tienen rezago de publicacion)"
    )


def consultar_detalle_indicador(codigo_o_nombre: str) -> None:
    """Muestra detalle reciente, metricas historicas, variaciones y guia de revision."""
    fecha_consulta_dt = datetime.now()
    fecha_consulta = fecha_consulta_dt.strftime("%Y-%m-%d %H:%M")

    encontrado = None
    for cod, meta in SERIES_BCRP.items():
        if codigo_o_nombre.strip().lower() in (
            cod.lower(),
            meta["nombre_corto"].lower(),
        ):
            encontrado = (cod, meta)
            break

    if not encontrado:
        print(f"  [!] No se encontro el indicador '{codigo_o_nombre}'.")
        return

    codigo, meta = encontrado
    col = meta["nombre_corto"]
    df_s = extraer_serie_bcrp(codigo, PERIODO_INICIO, PERIODO_FIN)
    if df_s.empty or len(df_s) < 2:
        print(f"  [!] No hay suficientes datos para {codigo} ({col}).")
        return

    df_s = df_s.rename(columns={codigo: col})
    previo = df_s.iloc[-2]
    ultimo = df_s.iloc[-1]
    f_ult = ultimo["fecha"].strftime("%Y-%m")
    f_ini = df_s["fecha"].min().strftime("%Y-%m")

    diag = diagnosticar_movimiento(
        col,
        float(ultimo[col]),
        float(previo[col]),
        ultimo_periodo=f_ult,
        fecha_consulta_dt=fecha_consulta_dt,
    )
    metricas = calcular_metricas_serie(df_s[col])

    var_3m = (
        float(ultimo[col]) - float(df_s.iloc[-4][col])
        if len(df_s) >= 4
        else None
    )
    var_12m = (
        float(ultimo[col]) - float(df_s.iloc[-13][col])
        if len(df_s) >= 13
        else None
    )

    print(f"\n  Detalle de indicador: {meta['titulo']} ({codigo})")
    print(f"  Fuente: BCRPData API | Consulta: {fecha_consulta} | Historico: {f_ini} a {f_ult}")
    print(f"  Frescura: {diag['estado_frescura']} - {diag['nota_frescura']}")
    print("  " + "-" * 72)
    print(f"  Ultimo valor ({f_ult}): {float(ultimo[col]):.2f} {meta['unidad']}")
    print(
        f"  Variacion vs. mes previo ({previo['fecha'].strftime('%Y-%m')}): "
        f"{diag['variacion_absoluta']:+.2f} [{diag['estado']}]"
    )
    if var_3m is not None:
        print(f"  Variacion vs. 3 meses atras: {var_3m:+.2f}")
    if var_12m is not None:
        print(f"  Variacion vs. 12 meses atras: {var_12m:+.2f}")
    if metricas:
        print(
            f"  Contexto historico: percentil {metricas['percentil_hist']:.1f} | "
            f"Z-score {metricas['z_score']:+.2f} | media hist. {metricas['media_hist']:.2f}"
        )
        print(
            f"  Medias moviles: MA(3m) {metricas['ma_3m']:.2f} | "
            f"MA(12m) {metricas['ma_12m']:.2f}"
        )
    print(f"\n  Que conlleva el resultado:\n    {diag['lectura_economica']}")
    print(f"\n  Que revisar para profundizar:\n    {diag['guia_revision']}\n")

    ultimos_12 = df_s.tail(12).copy()
    ultimos_12["periodo"] = ultimos_12["fecha"].dt.strftime("%Y-%m")
    print("  Ultimos 12 registros disponibles:")
    for _, row in ultimos_12.iterrows():
        print(f"    {row['periodo']}: {float(row[col]):.2f} {meta['unidad']}")


def ejecutar_pipeline(opcion_grupo: str = "6", abrir_doc: bool = True) -> None:
    """Ejecuta extraccion, analitica, cruces, Excel, CSV, grafico y PDF."""
    fecha_consulta_dt = datetime.now()
    fecha_consulta = fecha_consulta_dt.strftime("%Y-%m-%d %H:%M")

    grupo_cfg = GRUPOS_TEMATICOS.get(str(opcion_grupo), GRUPOS_TEMATICOS["6"])
    grupo_clave = grupo_cfg["clave"]
    grupo_nombre = grupo_cfg["nombre"]
    tag = grupo_cfg["archivo_tag"]

    os.makedirs("data/processed", exist_ok=True)
    os.makedirs("assets", exist_ok=True)

    series_filtradas = {
        cod: meta
        for cod, meta in SERIES_BCRP.items()
        if grupo_clave == "todo" or meta["grupo"] == grupo_clave
    }

    print(f"\n  Grupo: {grupo_nombre}")
    print(f"  Fecha de consulta: {fecha_consulta} | Fuente: BCRPData API\n")

    dfs = []
    for codigo, meta in series_filtradas.items():
        df_s = extraer_serie_bcrp(codigo, PERIODO_INICIO, PERIODO_FIN)
        if df_s.empty:
            print(f"  [!] Sin datos validos para {codigo} ({meta['nombre_corto']}).")
            continue
        f_min = df_s["fecha"].min().strftime("%Y-%m")
        f_max = df_s["fecha"].max().strftime("%Y-%m")
        print(f"  OK  {meta['nombre_corto']:<26} | {len(df_s):>3} obs | {f_min} a {f_max}")
        df_s = df_s.rename(columns={codigo: meta["nombre_corto"]})
        dfs.append(df_s)

    if not dfs:
        print("  [!] No se descargo ninguna serie.")
        return

    df_consolidado = dfs[0]
    for df_next in dfs[1:]:
        df_consolidado = pd.merge(df_consolidado, df_next, on="fecha", how="outer")
    df_consolidado = df_consolidado.sort_values("fecha").reset_index(drop=True)

    reporte_filas = []
    meta_filas = []
    ultimos_valores = {}
    meses_maximos = []

    print("\n  Resumen reciente e interpretacion por indicador:")
    print("  " + "-" * 72)
    for codigo, meta in series_filtradas.items():
        col = meta["nombre_corto"]
        if col not in df_consolidado.columns:
            continue
        serie_valida = df_consolidado[["fecha", col]].dropna()
        if len(serie_valida) < 2:
            continue

        previo = serie_valida.iloc[-2]
        ultimo = serie_valida.iloc[-1]
        ultimos_valores[col] = float(ultimo[col])

        f_ini = serie_valida["fecha"].min().strftime("%Y-%m")
        f_ult = ultimo["fecha"].strftime("%Y-%m")
        meses_maximos.append(f_ult)

        diag = diagnosticar_movimiento(
            col,
            float(ultimo[col]),
            float(previo[col]),
            ultimo_periodo=f_ult,
            fecha_consulta_dt=fecha_consulta_dt,
        )
        metricas = calcular_metricas_serie(serie_valida[col])
        ytd_val = calcular_ytd_serie(df_consolidado, col)

        pos_txt = metricas.get("posicion_resumen", "")
        print(
            f"  * {meta['titulo']} ({f_ult} | {diag['estado_frescura']}): "
            f"{ultimo[col]:.2f} {meta['unidad']} [prev: {previo[col]:.2f} | {diag['estado']}]"
        )
        if pos_txt:
            print(f"    Contexto: {pos_txt}")
        print(f"    -> {diag['lectura_economica']}")

        reporte_filas.append({
            "indicador": meta["titulo"],
            "codigo_bcrp": codigo,
            "inicio_disponible": f_ini,
            "ultimo_mes_disponible": f_ult,
            "estado_frescura": diag["estado_frescura"],
            "valor_anterior": round(float(previo[col]), 3),
            "valor_actual": round(float(ultimo[col]), 3),
            "variacion": diag["variacion_absoluta"],
            "unidad": meta["unidad"],
            "direccion": diag["estado"],
            "percentil_hist": metricas.get("percentil_hist"),
            "z_score": metricas.get("z_score"),
            "ma_3m": metricas.get("ma_3m"),
            "ma_12m": metricas.get("ma_12m"),
            "ytd_pct": ytd_val,
            "interpretacion_economica": diag["lectura_economica"],
            "guia_revision": diag["guia_revision"],
            "fuente": "BCRPData API",
            "fecha_consulta": fecha_consulta,
        })

        meta_filas.append({
            "fuente": "Banco Central de Reserva del Peru (BCRPData API)",
            "fecha_consulta": fecha_consulta,
            "codigo_bcrp": codigo,
            "indicador": meta["titulo"],
            "desde": f_ini,
            "hasta_ultimo_dato": f_ult,
            "estado_frescura": diag["estado_frescura"],
            "observaciones": len(serie_valida),
        })

    cruces = analizar_cruce_tematico(grupo_clave, ultimos_valores)
    notas_metodologicas = obtener_notas_metodologicas(grupo_clave)

    pares_rezagos = [
        ("tasa_referencia", "inflacion_12m", "Transmision monetaria (Tasa ref. vs. IPC 12m)"),
        ("terminos_intercambio_var", "tipo_cambio_venta", "Canal externo-cambiario (Terminos de intercambio vs. TC)"),
        ("exportaciones_fob_musd", "balanza_comercial_musd", "Impulso exportador vs. balanza comercial"),
        ("demanda_interna_12m", "importaciones_fob_musd", "Gasto interno vs. importaciones FOB"),
    ]
    rezagos_hallazgos = analizar_rezagos_pares(df_consolidado, pares_rezagos, max_rezago=6)

    print("\n  Cruces tematicos:")
    print("  " + "-" * 72)
    for idx, texto_cruce in enumerate(cruces, start=1):
        print(f"  {idx}. {texto_cruce}")

    if rezagos_hallazgos:
        print("\n  Dinamica temporal y correlaciones con rezagos:")
        print("  " + "-" * 72)
        for idx, item_rezago in enumerate(rezagos_hallazgos, start=1):
            print(f"  {idx}. {item_rezago}")

    cobertura_simple = _construir_cobertura_simple(meses_maximos)
    print(f"\n  Trazabilidad: Fuente BCRPData API | Consultado: {fecha_consulta}")
    print(f"  Cobertura: {cobertura_simple}")

    df_reporte = pd.DataFrame(reporte_filas)
    df_cruces = pd.DataFrame({
        "cruce_tematico": cruces,
        "fuente": "BCRPData API",
        "fecha_consulta": fecha_consulta,
    })
    df_rezagos = pd.DataFrame({"dinamica_rezagos": rezagos_hallazgos})
    df_meta = pd.DataFrame(meta_filas)
    df_notas = pd.DataFrame({"nota_metodologica": notas_metodologicas})

    ruta_csv = f"data/processed/resumen_{tag}.csv"
    ruta_excel = f"data/processed/reporte_{tag}.xlsx"
    ruta_img = f"assets/grafico_{tag}.png"
    ruta_pdf = f"data/processed/reporte_{tag}.pdf"

    df_reporte.to_csv(ruta_csv, index=False)
    with pd.ExcelWriter(ruta_excel, engine="openpyxl") as writer:
        df_reporte.to_excel(writer, sheet_name="Resumen_Indicadores", index=False)
        df_cruces.to_excel(writer, sheet_name="Cruces_Tematicos", index=False)
        if not df_rezagos.empty:
            df_rezagos.to_excel(writer, sheet_name="Dinamica_Rezagos", index=False)
        df_notas.to_excel(writer, sheet_name="Notas_Metodologicas", index=False)
        df_meta.to_excel(writer, sheet_name="Trazabilidad", index=False)
        df_consolidado.tail(60).to_excel(writer, sheet_name="Ultimos_60_Meses", index=False)

    generar_grafico_limpio(
        df_consolidado=df_consolidado,
        grupo_clave=grupo_clave,
        titulo_grupo=grupo_nombre,
        cobertura_simple=cobertura_simple,
        ruta_salida=ruta_img,
    )

    generar_reporte_pdf(
        ruta_pdf=ruta_pdf,
        titulo_grupo=grupo_nombre,
        fecha_consulta=fecha_consulta,
        cobertura_simple=cobertura_simple,
        filas_resumen=reporte_filas,
        cruces=cruces,
        notas_metodologicas=notas_metodologicas,
        rezagos=rezagos_hallazgos,
        ruta_grafico=ruta_img,
    )

    print("\n  Archivos generados:")
    print(f"  - {ruta_csv}")
    print(f"  - {ruta_excel}")
    print(f"  - {ruta_pdf}")
    print(f"  - {ruta_img}")

    if abrir_doc:
        abrir_archivo_windows(ruta_pdf)


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "6"
    if modo == "detalle" and len(sys.argv) > 2:
        consultar_detalle_indicador(sys.argv[2])
    else:
        abrir_arg = False if (len(sys.argv) > 2 and sys.argv[2] == "0") else True
        ejecutar_pipeline(opcion_grupo=modo, abrir_doc=abrir_arg)