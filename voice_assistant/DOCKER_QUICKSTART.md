# 🐳 Quick Docker Deployment Guide

## Prerequisites

1. **Install Docker Desktop for Windows**
   - Download: https://docs.docker.com/desktop/install/windows-install/
   - Install and restart your computer
   - Start Docker Desktop

2. **Verify Installation**
   ```powershell
   docker --version
   docker-compose --version
   ```

## One-Command Deployment

### Option 1: Automated Setup (Recommended)
```cmd
docker_setup.bat
```
This script will:
- ✅ Check Docker installation
- ✅ Create environment file
- ✅ Build and start all containers
- ✅ Download AI models
- ✅ Validate deployment

### Option 2: Manual Setup
```powershell
# 1. Create environment file
echo MONGO_PASSWORD=voice_assistant_2024 > .env

# 2. Build and start containers
docker-compose up --build -d

# 3. Download AI models
docker-compose exec ollama ollama pull deepseek-coder-v2:latest
docker-compose exec ollama ollama pull nomic-embed-text:latest

# 4. Validate deployment
python validate_docker.py
```

## What Gets Deployed

| Service | Port | Purpose |
|---------|------|---------|
| **Voice Assistant** | 8080 | Main application + health checks |
| **MongoDB** | 27017 | Database for documents & conversations |
| **Ollama** | 11434 | AI model server |

## Quick Validation

1. **Health Check:**
   ```powershell
   curl http://localhost:8080/health
   ```
   Should return: `{"status": "healthy"}`

2. **View Logs:**
   ```powershell
   docker-compose logs -f voice_assistant
   ```

3. **Check All Services:**
   ```powershell
   docker-compose ps
   ```

## Adding Documents

1. **Add files to knowledge base:**
   ```powershell
   # Copy your documents to the knowledge_base folder
   copy "your_document.pdf" knowledge_base\
   ```

2. **Process documents:**
   ```powershell
   # Documents are automatically processed when added
   # Or manually trigger processing:
   docker-compose exec voice_assistant python main.py --process-dir knowledge_base
   ```

## Daily Operations

### Start/Stop Services
```powershell
# Start
docker-compose up -d

# Stop
docker-compose down

# Restart
docker-compose restart
```

### View Logs
```powershell
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f voice_assistant
docker-compose logs -f ollama
docker-compose logs -f mongodb
```

### Backup Data
```powershell
# Create backup
docker-compose exec voice_assistant python backup_script.py

# Backup files are stored in ./backups/
```

### Update Application
```powershell
# Pull latest code and rebuild
git pull
docker-compose up --build -d
```

## Troubleshooting

### Services Won't Start
```powershell
# Check what's using the ports
netstat -ano | findstr :8080
netstat -ano | findstr :27017
netstat -ano | findstr :11434

# View detailed logs
docker-compose logs
```

### Out of Disk Space
```powershell
# Clean up Docker
docker system prune -a
docker volume prune
```

### Reset Everything
```powershell
# Stop and remove everything
docker-compose down -v

# Remove all Docker data (careful!)
docker system prune -a --volumes

# Start fresh
docker-compose up --build -d
```

## Production Deployment

For production deployment, use:
```powershell
# Use production configuration
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

## Support

- **Health Check:** http://localhost:8080/health
- **Statistics:** http://localhost:8080/stats
- **Logs:** `docker-compose logs -f`
- **Validation:** `python validate_docker.py`

---

**🎉 That's it! Your Voice Assistant is now running in Docker containers.**
