@echo off
echo 🔍 Pre-Docker Installation System Check
echo ==========================================
echo.

echo Checking Windows version...
systeminfo | findstr /B /C:"OS Name" /C:"OS Version"
echo.

echo Checking available disk space...
for /f "tokens=3" %%a in ('dir /-c %SystemDrive%\ ^| find "bytes free"') do set FreeSpace=%%a
set /a FreeSpaceGB=%FreeSpace:~0,-9%
echo Free disk space: %FreeSpaceGB% GB
if %FreeSpaceGB% LSS 10 (
    echo ⚠️  WARNING: Less than 10GB free space. Docker needs at least 10GB.
) else (
    echo ✅ Sufficient disk space available
)
echo.

echo Checking memory...
wmic computersystem get TotalPhysicalMemory /value | findstr "="
echo.

echo Checking if Hyper-V is available...
dism /online /get-features | findstr /i "Microsoft-Hyper-V"
echo.

echo Checking WSL status...
wsl --status 2>nul
if errorlevel 1 (
    echo ⚠️  WSL not found or not enabled
    echo    Docker Desktop will enable this during installation
) else (
    echo ✅ WSL is available
)
echo.

echo 📋 System Check Complete
echo.
echo Next steps after Docker Desktop download:
echo 1. Run the Docker Desktop installer
echo 2. Restart your computer when prompted
echo 3. Start Docker Desktop
echo 4. Run: docker_setup.bat
echo.
pause
