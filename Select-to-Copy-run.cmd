@echo off
chcp 65001 >nul
cd /d "%~dp0"

if not exist ".venv\Scripts\pythonw.exe" (
    echo Не найдено окружение .venv.
    pause
    exit /b 1
)

if not exist "Select-to-Copy.pyw" (
    echo Не найдена точка входа Select-to-Copy.pyw.
    pause
    exit /b 1
)

start "" ".venv\Scripts\pythonw.exe" "Select-to-Copy.pyw"
