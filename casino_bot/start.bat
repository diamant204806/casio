@echo off
REM Casino Bot Auto-Restart Script for Windows
REM This script ensures the bot restarts automatically if it crashes

setlocal enabledelayedexpansion

set "PROJECT_DIR=%~dp0"
set "LOG_FILE=%PROJECT_DIR%casino_bot.log"
set "PID_FILE=%PROJECT_DIR%casino_bot.pid"
set "MAX_CRASHES=10"
set "CRASH_WINDOW=300"

cd /d "%PROJECT_DIR%"

echo.
echo ========================================
echo 🎰 Casino Bot - Auto-Restart Manager
echo ========================================
echo Project Directory: %PROJECT_DIR%
echo Log File: %LOG_FILE%
echo.

REM Check if .env exists
if not exist "%PROJECT_DIR%.env" (
    echo ❌ Error: .env file not found!
    echo Please create .env file using .env.example as template
    pause
    exit /b 1
)

echo ✅ Configuration found

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Error: Python not found!
    echo Please install Python 3.10+ from https://www.python.org/
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set "PYTHON_VERSION=%%i"
echo ✅ Using Python: %PYTHON_VERSION%

REM Create virtual environment if needed
if not exist "venv" (
    echo.
    echo 📦 Creating virtual environment...
    python -m venv venv
    call venv\Scripts\activate.bat
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    echo ✅ Virtual environment ready
) else (
    call venv\Scripts\activate.bat
    echo ✅ Virtual environment activated
)

echo.

REM Main loop
setlocal enabledelayedexpansion
set "crash_count=0"
set "last_crash_time=0"

:loop

set /a crash_count+=1

echo.
echo ========================================
echo 🚀 Starting Casino Bot... (Attempt #!crash_count!)
echo Timestamp: %date% %time%
echo ========================================

python main.py

echo.
set "exit_code=!errorlevel!"
echo 🔴 Bot stopped with exit code: !exit_code!

if !exit_code! equ 0 (
    echo ✅ Bot stopped gracefully
    goto end
)

REM Check if max crashes reached
if !crash_count! geq %MAX_CRASHES% (
    echo.
    echo ❌ Maximum crash limit reached (%MAX_CRASHES%)
    echo Please check the log file for errors
    pause
    goto end
)

REM Wait before restart
set /a wait_time=5*!crash_count!
echo.
echo ⏳ Waiting !wait_time! seconds before restart...
timeout /t !wait_time! /nobreak

goto loop

:end
echo.
echo ✅ Casino Bot Manager - Exit
echo.
pause
