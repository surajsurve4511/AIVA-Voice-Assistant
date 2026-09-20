@echo off
ECHO Starting Voice Assistant...

REM Check if MongoDB is running
ECHO Checking MongoDB service...
sc query MongoDB > nul
IF ERRORLEVEL 1 (
    ECHO Starting MongoDB...
    REM Modify the path to MongoDB if needed
    START "" "C:\Program Files\MongoDB\Server\6.0\bin\mongod.exe" --dbpath=data
    TIMEOUT /T 5
)

REM Check if Ollama is running
ECHO Checking Ollama service...
TASKLIST /FI "IMAGENAME eq ollama.exe" | FIND /I "ollama.exe" > nul
IF ERRORLEVEL 1 (
    ECHO Starting Ollama...
    START "" "C:\Program Files\Ollama\ollama.exe" serve
    TIMEOUT /T 5
)

REM Activate Python environment if using one
IF EXIST "venv\Scripts\activate.bat" (
    ECHO Activating Python virtual environment...
    CALL venv\Scripts\activate.bat
)

REM Start the voice assistant
ECHO Starting voice assistant...
python main.py

PAUSE