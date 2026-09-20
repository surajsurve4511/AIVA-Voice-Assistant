@echo off
echo 🐳 Voice Assistant Docker Setup
echo ================================
echo.

REM Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker is not installed or not in PATH
    echo.
    echo Please install Docker Desktop first:
    echo 1. Download from: https://docs.docker.com/desktop/install/windows-install/
    echo 2. Install and restart your computer
    echo 3. Start Docker Desktop
    echo 4. Run this script again
    echo.
    pause
    exit /b 1
)

REM Check if Docker Compose is available
docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker Compose is not available
    echo Please ensure Docker Desktop is properly installed
    pause
    exit /b 1
)

echo ✅ Docker is installed and available
echo.

REM Create .env file if it doesn't exist
if not exist .env (
    echo 📝 Creating .env file...
    echo MONGO_PASSWORD=voice_assistant_2024 > .env
    echo COMPOSE_PROJECT_NAME=voice_assistant >> .env
    echo ✅ .env file created
    echo.
)

echo 🚀 Starting Voice Assistant with Docker...
echo.

REM Build and start services
echo 📦 Building and starting containers...
docker-compose up --build -d

if errorlevel 1 (
    echo ❌ Failed to start containers
    echo Check the logs with: docker-compose logs
    pause
    exit /b 1
)

echo ✅ Containers started successfully!
echo.

REM Wait for services to be ready
echo ⏳ Waiting for services to initialize...
timeout /t 10 /nobreak >nul

REM Check if Ollama is ready and pull models
echo 📥 Downloading AI models (this may take a few minutes)...
echo.

echo Pulling deepseek-coder-v2:latest...
docker-compose exec -T ollama ollama pull deepseek-coder-v2:latest

echo.
echo Pulling nomic-embed-text:latest...
docker-compose exec -T ollama ollama pull nomic-embed-text:latest

echo.
echo 🔍 Checking deployment health...

REM Wait a bit more for everything to be ready
timeout /t 5 /nobreak >nul

REM Test health endpoint
curl -f http://localhost:8080/health >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Health check endpoint not ready yet
    echo The services may still be starting up
    echo You can check manually at: http://localhost:8080/health
) else (
    echo ✅ Health check passed!
    echo 🌐 Web interface available at: http://localhost:8080/health
)

echo.
echo 🎉 Voice Assistant Docker deployment complete!
echo.
echo 📊 Service Status:
docker-compose ps

echo.
echo 📝 Useful commands:
echo   View logs:           docker-compose logs -f
echo   Stop services:       docker-compose down
echo   Restart services:    docker-compose restart
echo   Check health:        curl http://localhost:8080/health
echo.

echo Press any key to view real-time logs (Ctrl+C to exit logs)...
pause >nul
docker-compose logs -f
