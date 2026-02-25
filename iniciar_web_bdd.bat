@echo off
title BDD Test Runner
cd /d C:\proyectos\automatizacion_bdd

REM Activar entorno virtual
call venv\Scripts\activate

REM Abrir navegador despues de 2 segundos (en paralelo)
start /B cmd /c "timeout /t 2 /nobreak >nul && start http://localhost:5000"

REM Iniciar servidor Flask
python web_bdd\app.py

REM Al cerrar Flask, pausar para ver el error si lo hubo
echo.
echo Servidor detenido. Presiona cualquier tecla para cerrar.
pause >nul
