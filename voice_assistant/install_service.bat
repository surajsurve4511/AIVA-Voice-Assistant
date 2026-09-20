@echo off
REM Windows Service Installation Script for Voice Assistant

echo Installing Voice Assistant as Windows Service...
echo.

REM Check if NSSM is installed
nssm --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: NSSM (Non-Sucking Service Manager) is not installed.
    echo Please install NSSM first:
    echo   1. Download from: https://nssm.cc/download
    echo   2. Extract to C:\nssm
    echo   3. Add C:\nssm\win64 to your PATH
    echo.
    pause
    exit /b 1
)

REM Get current directory
set CURRENT_DIR=%~dp0
set PYTHON_PATH=%CURRENT_DIR%.venv\Scripts\python.exe

REM Check if virtual environment exists
if not exist "%PYTHON_PATH%" (
    echo ERROR: Virtual environment not found at %PYTHON_PATH%
    echo Please run setup first.
    pause
    exit /b 1
)

echo Installing service...
nssm install VoiceAssistant "%PYTHON_PATH%" "%CURRENT_DIR%main.py"
nssm set VoiceAssistant AppDirectory "%CURRENT_DIR%"
nssm set VoiceAssistant DisplayName "AI Voice Assistant"
nssm set VoiceAssistant Description "AI-powered voice assistant with document processing"
nssm set VoiceAssistant Start SERVICE_AUTO_START

REM Set environment variables
nssm set VoiceAssistant AppEnvironmentExtra PYTHONPATH="%CURRENT_DIR%"

echo.
echo Service installed successfully!
echo.
echo To start the service: nssm start VoiceAssistant
echo To stop the service:  nssm stop VoiceAssistant
echo To remove the service: nssm remove VoiceAssistant
echo.
pause
