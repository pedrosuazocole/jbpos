@echo off
title JBPOS - Sistema Punto de Venta
color 0A

echo ============================================
echo    JBPOS - Punto de Venta
echo    Iniciando sistema...
echo ============================================
echo.

cd /d "%~dp0"

:: 1. Verificar Python
where python >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python no esta instalado o no esta en el PATH.
    echo Instale Python desde https://www.python.org/downloads/
    pause
    exit /b 1
)
echo [OK] Python encontrado

:: 2. Instalar dependencias
echo.
echo [PASO 1/4] Instalando dependencias...
pip install -r requirements.txt >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Fallo al instalar dependencias.
    pause
    exit /b 1
)
echo [OK] Dependencias instaladas

:: 3. Crear base de datos si no existe
echo.
echo [PASO 2/4] Creando base de datos...
python create_db.py
echo [OK] Base de datos lista

:: 4. Inicializar tablas y datos demo
echo.
echo [PASO 3/4] Inicializando tablas y datos de prueba...
python init_db.py
echo [OK] Base de datos inicializada

:: 5. Iniciar servidor
echo.
echo [PASO 4/4] Iniciando servidor...
echo.
echo ============================================
echo    Sistema listo!
echo    Abra su navegador en: http://localhost:5000
echo    Usuario: admin
echo    Contrasena: admin123
echo ============================================
echo.
echo    Presione Ctrl+C para detener el servidor
echo.

start http://localhost:5000
python app.py

pause
