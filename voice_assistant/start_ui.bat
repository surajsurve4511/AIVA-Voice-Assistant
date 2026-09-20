@echo off
setlocal

REM Activate venv if exists
if exist .venv\Scripts\activate.bat (
  call .venv\Scripts\activate.bat
)

REM Start Flask UI
python app_ui.py

endlocal

