# 🐳 Docker Deployment Guide for Voice Assistant

## Prerequisites Installation

### 1. Install Docker Desktop for Windows

1. **Download Docker Desktop:**
   - Visit: https://docs.docker.com/desktop/install/windows-install/
   - Download Docker Desktop for Windows

2. **System Requirements:**
   - Windows 10 64-bit: Pro, Enterprise, or Education (Build 19041 or higher)
   - OR Windows 11 64-bit
   - WSL 2 feature enabled
   - Virtualization enabled in BIOS

3. **Install Steps:**
   ```powershell
   # Enable WSL 2 (if not already enabled)
   dism.exe /online /enable-feature /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart
   dism.exe /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart
   
   # Restart computer after enabling features
   # Then install Docker Desktop from the downloaded installer
   ```

4. **Alternative - Using Chocolatey:**
   ```powershell
   # If you have Chocolatey installed
   choco install docker-desktop
   ```

## Quick Docker Setup

### 1. Build and Start All Services
```powershell
# Build and start all containers
docker-compose up --build -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f voice_assistant
```

### 2. Initialize Models (First Run Only)
```powershell
# Pull required models in Ollama container
docker-compose exec ollama ollama pull deepseek-coder-v2:latest
docker-compose exec ollama ollama pull nomic-embed-text:latest
```

### 3. Verify Deployment
```powershell
# Check health endpoint
curl http://localhost:8080/health

# Or open in browser: http://localhost:8080/health
```

## Docker Configuration Files

### docker-compose.yml (Already Created)
```yaml
version: '3.8'
services:
  mongodb:
    image: mongo:7.0
    container_name: voice_assistant_db
    restart: always
    environment:
      MONGO_INITDB_ROOT_USERNAME: admin
      MONGO_INITDB_ROOT_PASSWORD: ${MONGO_PASSWORD:-password123}
    volumes:
      - mongodb_data:/data/db
      - ./backups:/backups
    ports:
      - "27017:27017"

  ollama:
    image: ollama/ollama:latest
    container_name: voice_assistant_ollama
    restart: always
    volumes:
      - ollama_data:/root/.ollama
    ports:
      - "11434:11434"
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:11434/api/version"]
      interval: 30s
      timeout: 10s
      retries: 3

  voice_assistant:
    build: .
    container_name: voice_assistant_app
    restart: always
    depends_on:
      - mongodb
      - ollama
    environment:
      - MONGODB_URI=mongodb://admin:${MONGO_PASSWORD:-password123}@mongodb:27017/voice_assistant?authSource=admin
      - OLLAMA_BASE_URL=http://ollama:11434
      - ENABLE_SCRIPT_EXECUTION=false
    volumes:
      - ./knowledge_base:/app/knowledge_base
      - ./logs:/app/logs
    ports:
      - "8080:8080"

volumes:
  mongodb_data:
  ollama_data:
```

## Docker Management Commands

### Basic Operations
```powershell
# Start services
docker-compose up -d

# Stop services
docker-compose down

# Restart services
docker-compose restart

# View logs
docker-compose logs -f [service_name]

# Execute commands in containers
docker-compose exec voice_assistant python -c "print('Hello from container')"
docker-compose exec mongodb mongosh
docker-compose exec ollama ollama list
```

### Development Commands
```powershell
# Rebuild after code changes
docker-compose up --build

# Scale services (if needed)
docker-compose up --scale voice_assistant=2

# Check resource usage
docker stats

# Clean up
docker-compose down -v  # Removes volumes too
docker system prune     # Clean unused images/containers
```

## Environment Configuration

### Create .env file for Docker
```bash
# .env
MONGO_PASSWORD=your_secure_password_here
COMPOSE_PROJECT_NAME=voice_assistant
```

## Troubleshooting

### Common Issues:

1. **Port Already in Use:**
   ```powershell
   # Check what's using the port
   netstat -ano | findstr :8080
   
   # Kill process if needed
   taskkill /PID <PID> /F
   ```

2. **Out of Disk Space:**
   ```powershell
   # Clean Docker cache
   docker system prune -a
   
   # Remove unused volumes
   docker volume prune
   ```

3. **Container Won't Start:**
   ```powershell
   # Check logs
   docker-compose logs [service_name]
   
   # Check Docker daemon
   docker info
   ```

4. **Models Not Downloaded:**
   ```powershell
   # Manually pull models
   docker-compose exec ollama ollama pull deepseek-coder-v2:latest
   docker-compose exec ollama ollama pull nomic-embed-text:latest
   ```

## Production Considerations

### Security
```yaml
# docker-compose.prod.yml
version: '3.8'
services:
  mongodb:
    # Use specific version tags
    image: mongo:7.0.4
    environment:
      MONGO_INITDB_ROOT_USERNAME: ${MONGO_USER}
      MONGO_INITDB_ROOT_PASSWORD: ${MONGO_PASSWORD}
    # Don't expose port publicly in production
    # ports: ["27017:27017"]  # Remove this line
    
  ollama:
    # Limit resources
    deploy:
      resources:
        limits:
          memory: 8G
          cpus: '4'
    
  voice_assistant:
    # Use specific image tag
    image: voice_assistant:v1.0.0
    environment:
      - LOG_LEVEL=WARNING  # Reduce log verbosity
      - ENABLE_SCRIPT_EXECUTION=false
    # Health check
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8080/health"]
      interval: 30s
      timeout: 10s
      retries: 3
```

### Monitoring with Portainer (Optional)
```powershell
# Install Portainer for web-based Docker management
docker volume create portainer_data
docker run -d -p 8000:8000 -p 9443:9443 --name portainer --restart=always -v /var/run/docker.sock:/var/run/docker.sock -v portainer_data:/data portainer/portainer-ce:latest
```

## Next Steps After Docker Installation

1. **Install Docker Desktop**
2. **Clone/ensure you're in the voice_assistant directory**
3. **Run the deployment commands:**
   ```powershell
   docker-compose up --build -d
   docker-compose exec ollama ollama pull deepseek-coder-v2:latest
   docker-compose exec ollama ollama pull nomic-embed-text:latest
   ```
4. **Test the deployment:**
   ```powershell
   curl http://localhost:8080/health
   ```

Would you like me to help you install Docker or proceed with any specific part of the setup?
