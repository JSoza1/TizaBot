@echo off
TITLE Bot APD - Buscando Ofertas...
cd /d "%~dp0"

echo ==============================================
echo        Buscando ofertas en APD (ABC)
echo ==============================================
echo.

:: Verifica si no existe un entorno virtual creado en la carpeta 'venv' y lo crea
IF NOT EXIST "venv\Scripts\python.exe" (
    echo [!] Entorno virtual no encontrado. Creando entorno virtual 'venv'...
    python -m venv venv
    echo [OK] Entorno virtual creado. Instalando dependencias...
    "venv\Scripts\python.exe" -m pip install --upgrade pip
    "venv\Scripts\python.exe" -m pip install -r requirements.txt
)

echo [OK] Entorno virtual detectado. Ejecutando con dependencias locales...
"venv\Scripts\python.exe" main.py

echo.
echo ==============================================
echo        Ejecucion finalizada!
echo ==============================================
pause
