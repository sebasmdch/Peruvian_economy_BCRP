"""Interpretacion economica, frescura temporal, cruces y notas metodologicas."""

from datetime import datetime

INTERPRETACIONES = {
    "tasa_referencia": {
        "sube": (
            "Postura monetaria mas restrictiva: encarece la liquidez interbancaria de corto "
            "plazo para anclar expectativas hacia el rango meta. Opera con rezagos sobre el "
            "credito y la demanda agregada sin fijar directamente las tasas de cada banco."
        ),
        "baja": (
            "Postura monetaria menos restrictiva o expansiva: reduce el costo del fondeo de "
            "muy corto plazo para apoyar credito, consumo e inversion cuando la inflacion "
            "converge al rango meta y las expectativas estan ancladas."
        ),
        "estable": (
            "Sin variacion frente al corte previo: senal de pausa o evaluacion del "
            "comportamiento de precios, expectativas y actividad (conviene verificar "
            "decisiones posteriores si existe rezago en la serie)."
        ),
    },
    "inflacion_12m": {
        "sube": (
            "Aceleracion inflacionaria interanual: mayor presion sobre el poder adquisitivo "
            "y el costo de vida frente al mismo mes del ano anterior."
        ),
        "baja": (
            "Desinflacion interanual: moderacion en el avance interanual de precios, "
            "favoreciendo el ingreso real y ampliando margen de maniobra monetaria."
        ),
        "estable": "Ritmo interanual de precios sin cambios relevantes frente al mes previo.",
    },
    "inflacion_mensual": {
        "sube": "Mayor variacion mensual de precios, vinculada a estacionalidad o choques de oferta.",
        "baja": "Menor variacion mensual de precios frente al registro del mes anterior.",
        "estable": "Variacion mensual de precios estable respecto al mes previo.",
    },
    "exp_inflacion_12m": {
        "sube": (
            "Expectativas de inflacion a 12 meses al alza: si se apartan del rango meta "
            "vigente (1%-3% desde 2007), elevan la exigencia de cautela del BCRP."
        ),
        "baja": (
            "Expectativas de inflacion a 12 meses a la baja: refuerzan el anclaje de "
            "precios y mejoran el entorno para decisiones monetarias."
        ),
        "estable": "Expectativas de inflacion a 12 meses estables frente a la encuesta previa.",
    },
    "pbi_var_12m": {
        "sube": "Aceleracion del crecimiento interanual de la produccion agregada.",
        "baja": "Desaceleracion o caida interanual de la actividad economica.",
        "estable": "Ritmo de crecimiento interanual similar al del periodo previo.",
    },
    "pbi_desest_mensual": {
        "sube": "Impulso mensual positivo en el PBI desestacionalizado (limpio de estacionalidad).",
        "baja": "Retroceso o frenazo mensual en el PBI desestacionalizado.",
        "estable": "Estabilidad mensual en el nivel desestacionalizado del PBI.",
    },
    "demanda_interna_12m": {
        "sube": (
            "Mayor dinamismo de la demanda interna (consumo e inversion local) en terminos "
            "interanuales."
        ),
        "baja": "Debilitamiento o moderacion del gasto interno interanual.",
        "estable": "Demanda interna interanual sin cambios marcados frente al mes anterior.",
    },
    "exp_pbi_12m": {
        "sube": "Mejora en las expectativas de crecimiento del PBI a 12 meses.",
        "baja": "Revision a la baja en las expectativas de crecimiento del PBI a 12 meses.",
        "estable": "Expectativas de crecimiento a 12 meses sin cambios relevantes.",
    },
    "exp_economia_3m": {
        "sube": (
            "Mejora en el indice de expectativas de la economia a 3 meses (>50 pts suele "
            "asociarse a tramo optimista)."
        ),
        "baja": "Deterioro en la confianza empresarial de corto plazo (3 meses).",
        "estable": "Confianza de corto plazo estable frente a la medicion previa.",
    },
    "tipo_cambio_venta": {
        "sube": (
            "Depreciacion del sol frente al dolar en promedio mensual: encarece importaciones "
            "y obligaciones en USD, pero mejora competitividad-precio exportadora."
        ),
        "baja": (
            "Apreciacion del sol frente al dolar en promedio mensual: abarata insumos "
            "importados en soles y modera presiones cambiarias."
        ),
        "estable": "Estabilidad cambiaria mensual en el promedio interbancario de venta.",
    },
    "exp_tc_12m": {
        "sube": "Agentes proyectan un tipo de cambio mas alto a 12 meses que en la encuesta previa.",
        "baja": "Agentes proyectan un tipo de cambio mas bajo a 12 meses que en la encuesta previa.",
        "estable": "Expectativa cambiaria a 12 meses estable frente a la medicion anterior.",
    },
    "balanza_comercial_musd": {
        "sube": (
            "Mayor superavit comercial (o menor deficit) en valores FOB: mayor entrada neta "
            "de divisas por comercio de bienes frente al corte previo."
        ),
        "baja": (
            "Menor superavit comercial (o mayor deficit) en valores FOB frente al periodo "
            "anterior, por menores exportaciones o mayores importaciones."
        ),
        "estable": "Saldo comercial en bienes sin variaciones marcadas frente al mes anterior.",
    },
    "exportaciones_fob_musd": {
        "sube": (
            "Mayor valor FOB exportado: suele reflejar mejores precios internacionales de "
            "materias primas o mayor volumen embarcado."
        ),
        "baja": (
            "Menor valor FOB exportado frente al mes previo, asociado a precios externos, "
            "estacionalidad o menor despacho."
        ),
        "estable": "Valor exportado mensual estable frente al registro previo.",
    },
    "importaciones_fob_musd": {
        "sube": (
            "Mayor valor FOB importado: puede responder a mayor demanda interna, compras de "
            "insumos/bienes de capital o precios externos mas altos."
        ),
        "baja": (
            "Menor valor FOB importado frente al mes previo, coherente con moderacion del "
            "gasto interno o menores precios de importacion."
        ),
        "estable": "Valor importado mensual sin cambios significativos frente al mes anterior.",
    },
    "terminos_intercambio_var": {
        "sube": (
            "Mejora en terminos de intercambio: los precios de exportacion avanzan mas (o caen "
            "menos) que los de importacion, elevando el ingreso real externo."
        ),
        "baja": (
            "Deterioro en terminos de intercambio: los precios de importacion pesan mas "
            "relativamente que los de exportacion, presionando el ingreso externo."
        ),
        "estable": "Variacion de terminos de intercambio similar a la del corte previo.",
    },
    "rin_musd": {
        "sube": (
            "Aumento de Reservas Internacionales Netas: mayor holgura de liquidez en moneda "
            "extranjera y respaldo frente a choques externos o episodios de volatilidad."
        ),
        "baja": (
            "Reduccion de Reservas Internacionales Netas frente al corte previo; conviene "
            "revisar si responde a valuacion, operaciones del tesoro/banca o flujos externos."
        ),
        "estable": "Nivel de Reservas Internacionales Netas estable frente al mes previo.",
    },
    "tamn_porc": {
        "sube": (
            "Aumento de la tasa activa promedio en soles: mayor costo financiero promedio "
            "para creditos en moneda nacional, relevante para empresas y hogares."
        ),
        "baja": (
            "Disminucion de la tasa activa promedio en soles: alivio gradual en el costo "
            "del financiamiento en moneda local."
        ),
        "estable": "Tasa activa promedio en soles sin cambios relevantes frente al mes previo.",
    },
    "tipmn_porc": {
        "sube": (
            "Aumento de la tasa pasiva promedio en soles: mayor remuneracion promedio para "
            "ahorros y depositos en moneda nacional."
        ),
        "baja": (
            "Disminucion de la tasa pasiva promedio en soles: menor rendimiento promedio "
            "de depositos en moneda local."
        ),
        "estable": "Tasa pasiva promedio en soles estable frente al mes anterior.",
    },
}

GUIA_REVISION_POR_INDICADOR = {
    "tasa_referencia": (
        "Contrastar con inflacion 12m, expectativas a 12m y actividad; recordar que los "
        "movimientos monetarios transmiten con rezagos sobre credito y demanda."
    ),
    "inflacion_12m": (
        "Separar choques transitorios (alimentos, energia, clima) de la tendencia subyacente "
        "y revisar expectativas a 12 meses frente al rango meta vigente (1%-3%)."
    ),
    "inflacion_mensual": (
        "Evaluar estacionalidad y contrastar con la variacion a 12 meses para distinguir "
        "un pico puntual de un cambio de tendencia."
    ),
    "exp_inflacion_12m": (
        "Comparar con el centro (2%) y techo (3%) del rango meta y con la tasa de referencia."
    ),
    "pbi_var_12m": (
        "Cruzar con demanda interna y PBI desestacionalizado para ver si el avance es "
        "amplio o responde a sectores primarios o bases estadisticas."
    ),
    "pbi_desest_mensual": (
        "Observar varios meses consecutivos antes de concluir tendencia y contrastar con "
        "expectativas empresariales."
    ),
    "demanda_interna_12m": (
        "Comparar con el PBI global para identificar si el impulso viene del gasto local "
        "o del sector externo."
    ),
    "exp_pbi_12m": "Contrastar con crecimiento efectivo reciente y expectativas de corto plazo.",
    "exp_economia_3m": "Ubicar frente al umbral neutral de 50 puntos y revisar direccion reciente.",
    "tipo_cambio_venta": (
        "Distinguir promedio mensual frente a cierre o cotizacion diaria; cruzar con "
        "balanza comercial, terminos de intercambio y expectativas a 12 meses."
    ),
    "exp_tc_12m": "Comparar con el nivel spot reciente y contexto externo/monetario.",
    "balanza_comercial_musd": (
        "Descomponer entre exportaciones FOB e importaciones FOB para identificar si el "
        "saldo cambia por ventas externas o compras de importacion."
    ),
    "exportaciones_fob_musd": (
        "Cruzar con terminos de intercambio para diferenciar efecto precios externos de "
        "volumen exportado."
    ),
    "importaciones_fob_musd": (
        "Contrastar con demanda interna e inversion para evaluar dinamismo del gasto "
        "local o precios de importacion."
    ),
    "terminos_intercambio_var": (
        "Relacionar con valor exportado y tipo de cambio como canal de ingreso externo."
    ),
    "rin_musd": (
        "Evaluar en nivel y tendencia de mediano plazo junto con balanza comercial y "
        "estabilidad cambiaria."
    ),
    "tamn_porc": (
        "Contrastar con tasa de referencia del BCRP y TIPMN para observar la velocidad "
        "de transmision y el margen financiero promedio."
    ),
    "tipmn_porc": (
        "Comparar con tasa de referencia y TAMN para evaluar remuneracion al ahorro y "
        "condiciones de liquidez en soles."
    ),
}


def _meses_desde_yyyymm(periodo_yyyymm: str, fecha_ref: datetime) -> int:
    """Calcula cuantos meses calendario hay entre ultimo dato y mes de referencia."""
    anio_d, mes_d = map(int, periodo_yyyymm.split("-"))
    idx_dato = anio_d * 12 + mes_d
    idx_ref = fecha_ref.year * 12 + fecha_ref.month
    return max(0, idx_ref - idx_dato)


def evaluar_frescura_serie(
    ultimo_periodo: str, fecha_consulta_dt: datetime | None = None
) -> dict:
    """Compara el ultimo mes disponible con el mes de consulta y el mes cerrado previo."""
    ref = fecha_consulta_dt or datetime.now()
    meses_atras = _meses_desde_yyyymm(ultimo_periodo, ref)
    mes_cerrado_esperado_idx = (ref.year * 12 + ref.month) - 2
    anio_esp, mes_esp = divmod(mes_cerrado_esperado_idx, 12)
    mes_esp_str = f"{anio_esp:04d}-{mes_esp + 1:02d}"

    if meses_atras <= 1:
        estado_frescura = "AL_DIA"
        nota = f"Actualizado al cierre mensual esperado ({ultimo_periodo})."
    elif meses_atras == 2:
        estado_frescura = "REZAGO_1_MES"
        nota = (
            f"Dato hasta {ultimo_periodo} (1 mes por detras de {mes_esp_str}); "
            "interpretar como corte previo al mes en curso."
        )
    else:
        estado_frescura = f"REZAGO_{meses_atras - 1}_MESES"
        nota = (
            f"Dato hasta {ultimo_periodo} (rezago de {meses_atras - 1} meses frente a "
            f"{mes_esp_str}); evitar concluir situacion vigente sin revisar actualizaciones."
        )

    return {
        "estado_frescura": estado_frescura,
        "mes_cerrado_referencia": mes_esp_str,
        "nota_frescura": nota,
    }


def diagnosticar_movimiento(
    nombre_corto: str,
    actual: float,
    previo: float,
    ultimo_periodo: str = "",
    fecha_consulta_dt: datetime | None = None,
    umbral: float = 0.01,
) -> dict:
    """Clasifica el movimiento reciente, evalua rezago y devuelve interpretacion."""
    diff = actual - previo
    if diff > umbral:
        estado = "sube"
    elif diff < -umbral:
        estado = "baja"
    else:
        estado = "estable"

    reglas = INTERPRETACIONES.get(nombre_corto, {})
    lectura_base = reglas.get(estado, "Sin regla de interpretacion configurada.")

    frescura = (
        evaluar_frescura_serie(ultimo_periodo, fecha_consulta_dt)
        if ultimo_periodo
        else {"estado_frescura": "SIN_FECHA", "nota_frescura": ""}
    )

    if frescura["estado_frescura"].startswith("REZAGO"):
        lectura_completa = f"{lectura_base} [{frescura['nota_frescura']}]"
    else:
        lectura_completa = lectura_base

    return {
        "estado": estado.upper(),
        "variacion_absoluta": round(diff, 3),
        "lectura_economica": lectura_completa,
        "estado_frescura": frescura["estado_frescura"],
        "nota_frescura": frescura["nota_frescura"],
        "guia_revision": GUIA_REVISION_POR_INDICADOR.get(
            nombre_corto,
            "Contrastar con series relacionadas y verificar la fecha de publicacion oficial.",
        ),
    }


def analizar_cruce_tematico(grupo_clave: str, ultimos_valores: dict) -> list[str]:
    """Genera lecturas cruzadas tipo consultoria entre indicadores del grupo."""
    cruces = []

    if grupo_clave in ("monetario_inflacion", "todo"):
        ipc_12m = ultimos_valores.get("inflacion_12m")
        exp_inf = ultimos_valores.get("exp_inflacion_12m")
        tasa = ultimos_valores.get("tasa_referencia")

        if ipc_12m is not None and exp_inf is not None:
            if exp_inf <= 3.0 and ipc_12m <= 3.0:
                cruces.append(
                    f"Dinamica de precios y expectativas: IPC 12m ({ipc_12m:.2f}%) y "
                    f"expectativa a 12m ({exp_inf:.2f}%) se mantienen dentro del rango meta "
                    "actual (1%-3%), respaldando anclaje de expectativas."
                )
            elif exp_inf > 3.0 or ipc_12m > 3.0:
                cruces.append(
                    f"Presion sobre precios y expectativas: IPC 12m ({ipc_12m:.2f}%) o "
                    f"expectativa a 12m ({exp_inf:.2f}%) superan el 3%; en los ultimos cortes "
                    "disponibles hay senales de alerta inflacionaria que piden cautela."
                )

        if tasa is not None and exp_inf is not None:
            tasa_real_ex_ante = tasa - exp_inf
            cruces.append(
                f"Postura monetaria real aproximada: tasa de referencia ({tasa:.2f}%) "
                f"frente a expectativa de inflacion a 12m ({exp_inf:.2f}%) implica una "
                f"tasa real ex-ante estimada de {tasa_real_ex_ante:+.2f} p.p."
            )

    if grupo_clave in ("crecimiento_expectativas", "todo"):
        pbi_12m = ultimos_valores.get("pbi_var_12m")
        pbi_desest = ultimos_valores.get("pbi_desest_mensual")
        dem_int = ultimos_valores.get("demanda_interna_12m")
        exp_pbi = ultimos_valores.get("exp_pbi_12m")
        conf_3m = ultimos_valores.get("exp_economia_3m")

        if pbi_12m is not None and dem_int is not None:
            if dem_int > pbi_12m:
                cruces.append(
                    f"Motor del crecimiento: la demanda interna ({dem_int:.2f}%) crece por "
                    f"encima del PBI global ({pbi_12m:.2f}%), indicando mayor traccion del "
                    "gasto interno (consumo e inversion)."
                )
            else:
                cruces.append(
                    f"Composicion de la actividad: PBI 12m en {pbi_12m:.2f}% frente a "
                    f"demanda interna en {dem_int:.2f}%; conviene evaluar el aporte externo "
                    "y el desglose sectorial."
                )

        if pbi_desest is not None and conf_3m is not None:
            tramo = "tramo optimista (>50 pts)" if conf_3m > 50 else "tramo cauteloso/pesimista (<50 pts)"
            cruces.append(
                f"Coyuntura y confianza: PBI desestacionalizado mensual en {pbi_desest:+.2f}% "
                f"y expectativas de economia a 3 meses en {conf_3m:.1f} pts ({tramo})."
            )

        if exp_pbi is not None and pbi_12m is not None:
            cruces.append(
                f"Horizonte a 12 meses: consenso de expectativa de PBI en {exp_pbi:.2f}% "
                f"frente a una variacion interanual reciente del PBI de {pbi_12m:.2f}%."
            )

    if grupo_clave in ("tipo_cambio", "todo"):
        tc_spot = ultimos_valores.get("tipo_cambio_venta")
        tc_exp = ultimos_valores.get("exp_tc_12m")
        if tc_spot is not None and tc_exp is not None:
            brecha_pct = ((tc_exp - tc_spot) / tc_spot) * 100
            cruces.append(
                f"Expectativa cambiaria: promedio venta en S/ {tc_spot:.3f} frente a "
                f"expectativa a 12 meses en S/ {tc_exp:.3f} "
                f"(variacion implicita esperada: {brecha_pct:+.2f}%)."
            )
        elif tc_exp is not None:
            cruces.append(
                f"Expectativa cambiaria disponible: expectativa a 12 meses en S/ {tc_exp:.3f}."
            )
        elif tc_spot is not None:
            cruces.append(
                f"Mercado cambiario: tipo de cambio interbancario venta promedio en S/ {tc_spot:.3f}."
            )

    if grupo_clave in ("comercio_internacional", "todo"):
        bc = ultimos_valores.get("balanza_comercial_musd")
        x_fob = ultimos_valores.get("exportaciones_fob_musd")
        m_fob = ultimos_valores.get("importaciones_fob_musd")
        ti_var = ultimos_valores.get("terminos_intercambio_var")

        if x_fob is not None and m_fob is not None:
            signo = "superavit" if (bc is not None and bc >= 0) else "deficit"
            bc_txt = f"US$ {bc:,.1f}M ({signo})" if bc is not None else "calculado por X-M"
            cruces.append(
                f"Intercambio comercial de bienes: exportaciones FOB por US$ {x_fob:,.1f}M "
                f"frente a importaciones FOB por US$ {m_fob:,.1f}M, resultando en una "
                f"balanza comercial de {bc_txt}."
            )

        if ti_var is not None:
            cruces.append(
                f"Precios de intercambio: variacion de terminos de intercambio de {ti_var:+.2f}% "
                "en el ultimo corte disponible."
            )

    if grupo_clave in ("financiero_reservas", "todo"):
        rin = ultimos_valores.get("rin_musd")
        tamn = ultimos_valores.get("tamn_porc")
        tipmn = ultimos_valores.get("tipmn_porc")

        if rin is not None:
            cruces.append(
                f"Colchon de liquidez externa: Reservas Internacionales Netas (RIN) en "
                f"US$ {rin:,.0f} millones en el ultimo registro disponible."
            )

        if tamn is not None and tipmn is not None:
            spread = tamn - tipmn
            cruces.append(
                f"Tasas promedio en soles: TAMN en {tamn:.2f}% y TIPMN en {tipmn:.2f}% "
                f"(brecha bruta de {spread:.2f} p.p.)."
            )

    if not cruces:
        cruces.append("No hay suficientes series activas en este grupo para armar cruces.")

    return cruces


def obtener_notas_metodologicas(grupo_clave: str) -> list[str]:
    """Devuelve notas tecnicas y criterios de revision al cierre del reporte."""
    notas = [
        "Vigencia y rezagos: distintas series oficiales se publican en fechas distintas; "
        "revisar siempre el mes del ultimo dato y su estado de frescura antes de concluir.",
        "Frecuencia y definicion: las series mensuales promedian o cierran en su respectivo "
        "periodo; en tipo de cambio, el promedio mensual refleja el mes completo y difiere "
        "de cotizaciones diarias o de cierre.",
        "Lectura conjunta: evitar interpretar un indicador aislado sin contrastarlo con "
        "variables complementarias (inflacion vs. expectativas/tasa; PBI vs. demanda interna "
        "y confianza; comercio exterior vs. tipo de cambio y RIN).",
    ]
    if grupo_clave == "financiero_reservas":
        notas.append(
            "Condiciones financieras: las tasas promedio del sistema reflejan composicion "
            "de cartera, plazos, riesgo crediticio y liquidez, no solo la tasa de referencia."
        )
    return notas