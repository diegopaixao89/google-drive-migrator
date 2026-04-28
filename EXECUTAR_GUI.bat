@echo off
REM Script para executar o Migrador de Google Drive - GUI
REM Autor: Claude Code + Diego Paixao
REM Data: 02/02/2026

echo.
echo ========================================
echo   Migrador de Google Drive - GUI
echo ========================================
echo.

REM Ir para o diretório do script
cd /d "%~dp0"

REM Verificar se Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRO] Python nao encontrado!
    echo.
    echo Por favor, instale Python 3.13+ e tente novamente.
    echo Download: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Perguntar qual versão executar
echo Escolha a versao:
echo.
echo 1 - Versao STANDARD (Tkinter - sem instalacao adicional)
echo 2 - Versao PREMIUM (CustomTkinter - visual moderno)
echo.
set /p escolha="Digite 1 ou 2: "

if "%escolha%"=="1" (
    echo.
    echo Executando versao STANDARD...
    echo.
    python migrador_drive_gui.py
) else if "%escolha%"=="2" (
    echo.
    echo Verificando se CustomTkinter esta instalado...
    python -c "import customtkinter" >nul 2>&1
    if errorlevel 1 (
        echo.
        echo [AVISO] CustomTkinter nao instalado!
        echo.
        set /p instalar="Deseja instalar agora? (S/N): "
        if /i "!instalar!"=="S" (
            echo.
            echo Instalando CustomTkinter...
            pip install customtkinter
            echo.
            echo Instalacao concluida!
            echo.
        ) else (
            echo.
            echo Cancelado. Execute novamente apos instalar.
            pause
            exit /b 1
        )
    )
    echo.
    echo Executando versao PREMIUM...
    echo.
    python migrador_drive_gui_moderno.py
) else (
    echo.
    echo [ERRO] Opcao invalida!
    pause
    exit /b 1
)

REM Se chegou aqui, programa fechou normalmente
echo.
pause
