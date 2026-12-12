@echo off
chcp 65001 >nul
cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" (
    set "PYTHON_EXE=.venv\Scripts\python.exe"
) else (
    set "PYTHON_EXE=python"
)

:MENU
echo.
echo  Peruvian Economy BCRP - Menu Principal
echo  ------------------------------------------------------------------
echo   1. Politica Monetaria, Inflacion y Expectativas de Precios
echo   2. Crecimiento, Demanda Interna y Expectativas Economicas
echo   3. Tipo de Cambio y Expectativas Cambiarias
echo   4. Comercio Internacional y Sector Externo
echo   5. Condiciones Financieras y Reservas Internacionales
echo   6. Tablero Integral de Consultoria Macroeconomica
echo   7. Consultar un indicador por separado (lista numerada)
echo   0. Salir
echo  ------------------------------------------------------------------
set /p OPCION="  Opcion [0-7]: "

if "%OPCION%"=="0" goto FIN
if "%OPCION%"=="1" goto EJECUTAR_GRUPO
if "%OPCION%"=="2" goto EJECUTAR_GRUPO
if "%OPCION%"=="3" goto EJECUTAR_GRUPO
if "%OPCION%"=="4" goto EJECUTAR_GRUPO
if "%OPCION%"=="5" goto EJECUTAR_GRUPO
if "%OPCION%"=="6" goto EJECUTAR_GRUPO
if "%OPCION%"=="7" goto MENU_INDICADORES

echo  [!] Seleccion no valida. Ingresa un numero del 0 al 7.
goto MENU

:EJECUTAR_GRUPO
echo.
echo  Consultando BCRPData y generando CSV, Excel, PDF y grafico...
"%PYTHON_EXE%" pipeline.py %OPCION% 1
echo.
pause
goto MENU

:MENU_INDICADORES
echo.
echo  Indicadores por separado (en orden):
echo   -----------------------------------------------------------------
echo    1. Tasa de interes de referencia del BCRP (tasa_referencia)
echo    2. IPC Lima Metropolitana - Var. %% 12 meses (inflacion_12m)
echo    3. IPC Lima Metropolitana - Var. %% mensual (inflacion_mensual)
echo    4. Expectativa de inflacion a 12 meses (exp_inflacion_12m)
echo    5. PBI global - Variacion %% 12 meses (pbi_var_12m)
echo    6. PBI desestacionalizado - Var. %% mensual (pbi_desest_mensual)
echo    7. Demanda interna - Variacion %% 12 meses (demanda_interna_12m)
echo    8. Expectativa de crecimiento del PBI a 12 meses (exp_pbi_12m)
echo    9. Indice de expectativas de la economia a 3 meses (exp_economia_3m)
echo   10. TC interbancario venta promedio (tipo_cambio_venta)
echo   11. Expectativa de tipo de cambio a 12 meses (exp_tc_12m)
echo   12. Balanza comercial FOB (balanza_comercial_musd)
echo   13. Exportaciones FOB (exportaciones_fob_musd)
echo   14. Importaciones FOB (importaciones_fob_musd)
echo   15. Terminos de intercambio - var. %% (terminos_intercambio_var)
echo   16. Reservas Internacionales Netas - RIN (rin_musd)
echo   17. Tasa activa promedio en moneda nacional - TAMN (tamn_porc)
echo   18. Tasa pasiva promedio en moneda nacional - TIPMN (tipmn_porc)
echo    0. Volver al menu principal
echo   -----------------------------------------------------------------
set /p NUM_IND="  Elige un indicador [0-18]: "

if "%NUM_IND%"=="0" goto MENU
if "%NUM_IND%"=="1"  set "COD_IND=tasa_referencia" & goto RUN_IND
if "%NUM_IND%"=="2"  set "COD_IND=inflacion_12m" & goto RUN_IND
if "%NUM_IND%"=="3"  set "COD_IND=inflacion_mensual" & goto RUN_IND
if "%NUM_IND%"=="4"  set "COD_IND=exp_inflacion_12m" & goto RUN_IND
if "%NUM_IND%"=="5"  set "COD_IND=pbi_var_12m" & goto RUN_IND
if "%NUM_IND%"=="6"  set "COD_IND=pbi_desest_mensual" & goto RUN_IND
if "%NUM_IND%"=="7"  set "COD_IND=demanda_interna_12m" & goto RUN_IND
if "%NUM_IND%"=="8"  set "COD_IND=exp_pbi_12m" & goto RUN_IND
if "%NUM_IND%"=="9"  set "COD_IND=exp_economia_3m" & goto RUN_IND
if "%NUM_IND%"=="10" set "COD_IND=tipo_cambio_venta" & goto RUN_IND
if "%NUM_IND%"=="11" set "COD_IND=exp_tc_12m" & goto RUN_IND
if "%NUM_IND%"=="12" set "COD_IND=balanza_comercial_musd" & goto RUN_IND
if "%NUM_IND%"=="13" set "COD_IND=exportaciones_fob_musd" & goto RUN_IND
if "%NUM_IND%"=="14" set "COD_IND=importaciones_fob_musd" & goto RUN_IND
if "%NUM_IND%"=="15" set "COD_IND=terminos_intercambio_var" & goto RUN_IND
if "%NUM_IND%"=="16" set "COD_IND=rin_musd" & goto RUN_IND
if "%NUM_IND%"=="17" set "COD_IND=tamn_porc" & goto RUN_IND
if "%NUM_IND%"=="18" set "COD_IND=tipmn_porc" & goto RUN_IND

echo  [!] Seleccion no valida.
goto MENU_INDICADORES

:RUN_IND
echo.
"%PYTHON_EXE%" pipeline.py detalle "%COD_IND%"
echo.
pause
goto MENU_INDICADORES

:FIN
exit /b 0