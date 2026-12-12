"""Metricas cuantitativas de contexto historico, tendencia y correlaciones con rezagos."""

import numpy as np
import pandas as pd


def calcular_metricas_serie(serie: pd.Series) -> dict:
    """Calcula percentil historico, Z-score, medias moviles y acumulado anual (YTD)."""
    s = serie.dropna().astype(float)
    if s.empty:
        return {}

    ultimo_val = float(s.iloc[-1])
    media_hist = float(s.mean())
    std_hist = float(s.std(ddof=1)) if len(s) > 1 else 0.0

    percentil = float((s <= ultimo_val).mean() * 100.0)
    z_score = float((ultimo_val - media_hist) / std_hist) if std_hist > 1e-12 else 0.0

    if percentil >= 80:
        posicion_txt = f"tramo alto historico (p{percentil:.0f}, z={z_score:+.2f})"
    elif percentil <= 20:
        posicion_txt = f"tramo bajo historico (p{percentil:.0f}, z={z_score:+.2f})"
    else:
        posicion_txt = f"rango habitual historico (p{percentil:.0f}, z={z_score:+.2f})"

    ma_3m = float(s.tail(3).mean()) if len(s) >= 3 else ultimo_val
    ma_12m = float(s.tail(12).mean()) if len(s) >= 12 else ultimo_val

    return {
        "percentil_hist": round(percentil, 1),
        "z_score": round(z_score, 2),
        "media_hist": round(media_hist, 2),
        "ma_3m": round(ma_3m, 2),
        "ma_12m": round(ma_12m, 2),
        "posicion_resumen": posicion_txt,
    }


def calcular_ytd_serie(df_consolidado: pd.DataFrame, col: str) -> float | None:
    """Calcula variacion acumulada en el ultimo anio calendario disponible (YTD)."""
    if col not in df_consolidado.columns:
        return None
    sub = df_consolidado[["fecha", col]].dropna()
    if sub.empty:
        return None

    anio_ref = int(sub["fecha"].max().year)
    tramo_anio = sub[sub["fecha"].dt.year == anio_ref]
    if len(tramo_anio) < 2:
        return None

    primer_val = float(tramo_anio[col].iloc[0])
    ultimo_val = float(tramo_anio[col].iloc[-1])
    if abs(primer_val) < 1e-12:
        return round(ultimo_val - primer_val, 2)
    return round(((ultimo_val - primer_val) / abs(primer_val)) * 100.0, 2)


def analizar_rezagos_pares(
    df_consolidado: pd.DataFrame,
    pares: list[tuple[str, str, str]],
    max_rezago: int = 6,
) -> list[str]:
    """Evalua correlaciones en rezagos (-max_rezago a +max_rezago meses) para pares clave."""
    hallazgos = []

    for col_x, col_y, descripcion in pares:
        if col_x not in df_consolidado.columns or col_y not in df_consolidado.columns:
            continue

        mejor_corr = None
        mejor_lag = 0

        for lag in range(-max_rezago, max_rezago + 1):
            # lag > 0: col_x antecede a col_y por `lag` meses
            # lag < 0: col_y antecede a col_x por `abs(lag)` meses
            if lag >= 0:
                x_shift = df_consolidado[col_x].shift(lag)
                y_serie = df_consolidado[col_y]
            else:
                x_shift = df_consolidado[col_x]
                y_serie = df_consolidado[col_y].shift(abs(lag))

            par_df = pd.DataFrame({"x": x_shift, "y": y_serie}).dropna()
            if len(par_df) < 24:
                continue

            corr = float(par_df["x"].corr(par_df["y"]))
            if np.isnan(corr):
                continue

            if mejor_corr is None or abs(corr) > abs(mejor_corr):
                mejor_corr = corr
                mejor_lag = lag

        if mejor_corr is not None:
            if mejor_lag > 0:
                direccion_lag = f"{col_x} lidera a {col_y} en {mejor_lag} mes(es)"
            elif mejor_lag < 0:
                direccion_lag = f"{col_y} lidera a {col_x} en {abs(mejor_lag)} mes(es)"
            else:
                direccion_lag = "movimiento contemporaneo (rezago 0)"

            hallazgos.append(
                f"{descripcion}: mayor asociacion historica con r={mejor_corr:+.2f} "
                f"({direccion_lag})."
            )

    return hallazgos