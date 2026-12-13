@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (set "PY=python") else (set "PY=py")
%PY% -m pip install -r requirements.txt
if errorlevel 1 goto error
%PY% main.py
if errorlevel 1 goto error
exit /b 0
:error
echo No se pudo iniciar. Comprueba que Python este instalado.
pause
