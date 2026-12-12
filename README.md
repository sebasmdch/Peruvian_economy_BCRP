# Peruvian Economy BCRP: Consultoria Macroeconomica e Interpretacion

Pipeline en Python que extrae series historicas desde la API publica de **BCRPData**
(`estadisticas.bcrp.gob.pe`), evalua la frescura de los datos frente al calendario de consulta,
calcula cruces tematicos y genera reportes en CSV, Excel y PDF junto con graficos por paneles.

## Grupos y cobertura
1. **Politica Monetaria, Inflacion y Expectativas de Precios**: tasa de referencia, IPC 12m, IPC mensual y expectativas de inflacion a 12 meses (con bandas historicas del rango meta oficial del BCRP: 1.5%-3.5% en 2002-2007 y 1.0%-3.0% desde 2007).
2. **Crecimiento, Demanda Interna y Expectativas Economicas**: PBI interanual, PBI desestacionalizado, demanda interna, expectativa de PBI a 12m y confianza economica a 3m.
3. **Tipo de Cambio y Expectativas Cambiarias**: TC interbancario venta promedio mensual y expectativa de TC a 12m.
4. **Comercio Internacional y Sector Externo**: balanza comercial, exportaciones FOB, importaciones FOB y terminos de intercambio.
5. **Condiciones Financieras y Reservas Internacionales**: RIN y tasas promedio en moneda nacional (TAMN / TIPMN).
6. **Tablero Integral**: vista consolidada de los bloques anteriores.

## Ejecucion
```bash
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
consultar_bcrp.bat