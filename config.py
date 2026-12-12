"""Configuracion de series BCRPData, grupos tematicos y parametros de consulta."""

SERIES_BCRP = {
    # Grupo 1: Politica Monetaria, Inflacion y Expectativas de Precios
    "PD04722MM": {
        "nombre_corto": "tasa_referencia",
        "titulo": "Tasa de interes de referencia del BCRP (%)",
        "unidad": "%",
        "grupo": "monetario_inflacion",
    },
    "PN01273PM": {
        "nombre_corto": "inflacion_12m",
        "titulo": "IPC Lima Metropolitana - Var. % 12 meses",
        "unidad": "%",
        "grupo": "monetario_inflacion",
    },
    "PN01271PM": {
        "nombre_corto": "inflacion_mensual",
        "titulo": "IPC Lima Metropolitana - Var. % mensual",
        "unidad": "%",
        "grupo": "monetario_inflacion",
    },
    "PD12912AM": {
        "nombre_corto": "exp_inflacion_12m",
        "titulo": "Expectativa de inflacion a 12 meses (%)",
        "unidad": "%",
        "grupo": "monetario_inflacion",
    },
    # Grupo 2: Crecimiento, Demanda Interna y Expectativas de Actividad
    "PN01728AM": {
        "nombre_corto": "pbi_var_12m",
        "titulo": "PBI global - Variacion % 12 meses",
        "unidad": "%",
        "grupo": "crecimiento_expectativas",
    },
    "PN01731AM": {
        "nombre_corto": "pbi_desest_mensual",
        "titulo": "PBI desestacionalizado - Var. % mensual",
        "unidad": "%",
        "grupo": "crecimiento_expectativas",
    },
    "PN01732AM": {
        "nombre_corto": "demanda_interna_12m",
        "titulo": "Demanda interna - Variacion % 12 meses",
        "unidad": "%",
        "grupo": "crecimiento_expectativas",
    },
    "PD38048AM": {
        "nombre_corto": "exp_pbi_12m",
        "titulo": "Expectativa de crecimiento del PBI a 12 meses (%)",
        "unidad": "%",
        "grupo": "crecimiento_expectativas",
    },
    "PD38045AM": {
        "nombre_corto": "exp_economia_3m",
        "titulo": "Indice de expectativas de la economia a 3 meses (pts)",
        "unidad": "pts",
        "grupo": "crecimiento_expectativas",
    },
    # Grupo 3: Tipo de Cambio y Expectativas Cambiarias
    "PN01206PM": {
        "nombre_corto": "tipo_cambio_venta",
        "titulo": "TC interbancario venta - promedio del periodo (S/ por US$)",
        "unidad": "S/",
        "grupo": "tipo_cambio",
    },
    "PD38049AM": {
        "nombre_corto": "exp_tc_12m",
        "titulo": "Expectativa de tipo de cambio a 12 meses (S/ por US$)",
        "unidad": "S/",
        "grupo": "tipo_cambio",
    },
    # Grupo 4: Comercio Internacional y Sector Externo
    "PN38723BM": {
        "nombre_corto": "balanza_comercial_musd",
        "titulo": "Balanza comercial - valores FOB (millones US$)",
        "unidad": "mill. US$",
        "grupo": "comercio_internacional",
    },
    "PN38714BM": {
        "nombre_corto": "exportaciones_fob_musd",
        "titulo": "Exportaciones FOB (millones US$)",
        "unidad": "mill. US$",
        "grupo": "comercio_internacional",
    },
    "PN38718BM": {
        "nombre_corto": "importaciones_fob_musd",
        "titulo": "Importaciones FOB (millones US$)",
        "unidad": "mill. US$",
        "grupo": "comercio_internacional",
    },
    "PN38726BM": {
        "nombre_corto": "terminos_intercambio_var",
        "titulo": "Terminos de intercambio - variacion %",
        "unidad": "%",
        "grupo": "comercio_internacional",
    },
    # Grupo 5: Condiciones Financieras y Reservas Internacionales
    "PN00016MM": {
        "nombre_corto": "rin_musd",
        "titulo": "Reservas Internacionales Netas - RIN (millones US$)",
        "unidad": "mill. US$",
        "grupo": "financiero_reservas",
    },
    "PN07817FM": {
        "nombre_corto": "tamn_porc",
        "titulo": "Tasa activa promedio en moneda nacional - TAMN (%)",
        "unidad": "%",
        "grupo": "financiero_reservas",
    },
    "PN07818FM": {
        "nombre_corto": "tipmn_porc",
        "titulo": "Tasa pasiva promedio en moneda nacional - TIPMN (%)",
        "unidad": "%",
        "grupo": "financiero_reservas",
    },
}

GRUPOS_TEMATICOS = {
    "1": {
        "clave": "monetario_inflacion",
        "nombre": "Politica Monetaria, Inflacion y Expectativas de Precios",
        "archivo_tag": "monetario_inflacion",
    },
    "2": {
        "clave": "crecimiento_expectativas",
        "nombre": "Crecimiento, Demanda Interna y Expectativas Economicas",
        "archivo_tag": "crecimiento_expectativas",
    },
    "3": {
        "clave": "tipo_cambio",
        "nombre": "Tipo de Cambio y Expectativas Cambiarias",
        "archivo_tag": "tipo_cambio",
    },
    "4": {
        "clave": "comercio_internacional",
        "nombre": "Comercio Internacional y Sector Externo",
        "archivo_tag": "comercio_internacional",
    },
    "5": {
        "clave": "financiero_reservas",
        "nombre": "Condiciones Financieras y Reservas Internacionales",
        "archivo_tag": "financiero_reservas",
    },
    "6": {
        "clave": "todo",
        "nombre": "Tablero Integral de Consultoria Macroeconomica",
        "archivo_tag": "tablero_integral",
    },
}

PERIODO_INICIO = "2000-01"
PERIODO_FIN = "2026-12"