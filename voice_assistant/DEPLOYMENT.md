# Deployment Options

## Windows (Recommended for end users)

### 1) Local app with simple web UI

- Requirements: Python 3.11+, Ollama installed and running, MongoDB (local or Docker), Tesseract OCR.
- Setup:
  1. Install Python dependencies: `pip install -r requirements.txt`
  2. Create `.env` using the `.env.sample` values.
  3. Start UI: double-click `start_ui.bat` (opens http://localhost:5000).

### 2) Portable .exe (PyInstaller)

1. Install PyInstaller: `pip install pyinstaller`
2. Build: `pyinstaller --noconfirm --onefile --add-data "templates;templates" app_ui.py`
   - On Windows, use `;` as separator in `--add-data`.
3. The executable will be under `dist/app_ui.exe`.
4. Ship the following on the pendrive:
   - `dist/app_ui.exe`
   - `knowledge_base/` (optional content)
   - `.env` (preconfigured), `README.md`
   - Ensure the target PC has Ollama (with the model pulled) and MongoDB reachable.

Note: OCR (tesseract) and ffmpeg/portaudio are system-level deps; users may need installers.

## Docker (Developer/Server)

1. `docker compose build`
2. `docker compose up -d`
3. Health: `http://localhost:8080/health`

# Voice Assistant - Production Deployment Guide

## Local Production Setup

### 1. Environment Configuration
Create a production environment file:

```bash
# .env.production
MONGODB_URI=mongodb://localhost:27017
MONGODB_DB=voice_assistant_prod
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=deepseek-coder-v2:latest
SPEECH_RATE=200
SPEECH_VOLUME=1.0
OCR_LANG=eng
ENABLE_SCRIPT_EXECUTION=false  # Disable for security in production
ENABLE_FILE_ACCESS=true
RESTRICTED_PATHS=C:\Windows,C:\Program Files,C:\Users\*\AppData
LOG_LEVEL=INFO
```

### 2. Windows Service Setup
Use NSSM (Non-Sucking Service Manager) to run as Windows service:

```powershell
# Download and install NSSM
choco install nssm

# Install the service
nssm install VoiceAssistant "C:\path\to\python.exe" "C:\path\to\voice_assistant\main.py"
nssm set VoiceAssistant AppDirectory "C:\path\to\voice_assistant"
nssm set VoiceAssistant DisplayName "AI Voice Assistant"
nssm set VoiceAssistant Description "AI-powered voice assistant with document processing"

# Start the service
nssm start VoiceAssistant
```

### 3. Auto-startup Configuration
```powershell
# Create startup script
# startup.ps1
Set-Location "C:\path\to\voice_assistant"
conda activate base
Start-Process -FilePath "ollama" -ArgumentList "serve" -WindowStyle Hidden
Start-Sleep -Seconds 10
python main.py --watch
```

## Docker Deployment

### 1. Multi-container Setup with Docker Compose
```yaml
# docker-compose.yml
version: '3.8'
services:
  mongodb:
    image: mongo:7.0
    container_name: voice_assistant_db
    restart: always
    environment:
      MONGO_INITDB_ROOT_USERNAME: admin
      MONGO_INITDB_ROOT_PASSWORD: password123
    volumes:
      - mongodb_data:/data/db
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
    environment:
      - OLLAMA_MODELS=/root/.ollama/models

  voice_assistant:
    build: .
    container_name: voice_assistant_app
    restart: always
    depends_on:
      - mongodb
      - ollama
    environment:
      - MONGODB_URI=mongodb://admin:password123@mongodb:27017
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

### 2. Dockerfile
```dockerfile
# Dockerfile
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    poppler-utils \
    libportaudio2 \
    libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -s /bin/bash assistant
RUN chown -R assistant:assistant /app
USER assistant

# Expose port for web interface (if added)
EXPOSE 8080

CMD ["python", "main.py"]
```

## Cloud Deployment Options

### 1. AWS EC2 Deployment
```bash
# User data script for EC2 instance
#!/bin/bash
yum update -y
yum install -y python3 python3-pip git

# Install Docker
yum install -y docker
systemctl start docker
systemctl enable docker

# Install Docker Compose
curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
chmod +x /usr/local/bin/docker-compose

# Clone and setup application
git clone <your-repo-url> /opt/voice_assistant
cd /opt/voice_assistant
docker-compose up -d
```

### 2. Azure Container Instances
```yaml
# azure-deployment.yml
apiVersion: 2019-12-01
location: eastus
name: voice-assistant-group
properties:
  containers:
  - name: voice-assistant
    properties:
      image: your-registry/voice-assistant:latest
      resources:
        requests:
          cpu: 1
          memoryInGb: 2
      ports:
      - port: 8080
      environmentVariables:
      - name: MONGODB_URI
        value: <your-cosmos-db-connection-string>
      - name: OLLAMA_BASE_URL
        value: <your-ollama-endpoint>
  osType: Linux
  restartPolicy: Always
tags: {}
type: Microsoft.ContainerInstance/containerGroups
```

## Security Considerations

### 1. Production Security Settings
```python
# config_production.py additions
import ssl
import os

# Security settings
ENABLE_SCRIPT_EXECUTION = False  # Disable script execution in production
ALLOWED_HOSTS = ['localhost', '127.0.0.1', 'your-domain.com']
SECRET_KEY = os.getenv('SECRET_KEY', 'change-this-in-production')

# MongoDB with authentication
MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb://user:pass@localhost:27017/voice_assistant?authSource=admin')

# SSL/TLS settings
USE_SSL = os.getenv('USE_SSL', 'false').lower() == 'true'
SSL_CERT_PATH = os.getenv('SSL_CERT_PATH', '')
SSL_KEY_PATH = os.getenv('SSL_KEY_PATH', '')

# Rate limiting
MAX_REQUESTS_PER_MINUTE = int(os.getenv('MAX_REQUESTS_PER_MINUTE', '60'))

# File upload restrictions
MAX_FILE_SIZE_MB = int(os.getenv('MAX_FILE_SIZE_MB', '10'))
ALLOWED_FILE_EXTENSIONS = ['.pdf', '.docx', '.txt', '.md']
```

### 2. Firewall Configuration
```powershell
# Windows Firewall rules
New-NetFirewallRule -DisplayName "Voice Assistant MongoDB" -Direction Inbound -Protocol TCP -LocalPort 27017 -Action Allow
New-NetFirewallRule -DisplayName "Voice Assistant Ollama" -Direction Inbound -Protocol TCP -LocalPort 11434 -Action Allow
New-NetFirewallRule -DisplayName "Voice Assistant Web" -Direction Inbound -Protocol TCP -LocalPort 8080 -Action Allow
```

## Monitoring and Logging

### 1. Enhanced Logging Configuration
```python
# logging_config.py
import logging
import logging.handlers
from pathlib import Path

def setup_production_logging():
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
    )
    
    # File handler with rotation
    file_handler = logging.handlers.RotatingFileHandler(
        log_dir / 'voice_assistant.log',
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5
    )
    file_handler.setFormatter(detailed_formatter)
    file_handler.setLevel(logging.INFO)
    
    # Error file handler
    error_handler = logging.handlers.RotatingFileHandler(
        log_dir / 'errors.log',
        maxBytes=10*1024*1024,
        backupCount=5
    )
    error_handler.setFormatter(detailed_formatter)
    error_handler.setLevel(logging.ERROR)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(error_handler)
```

### 2. Health Check Endpoint
```python
# health_check.py
from flask import Flask, jsonify
import threading
import time

app = Flask(__name__)

@app.route('/health')
def health_check():
    """Health check endpoint for load balancers"""
    try:
        # Check MongoDB connection
        from database.mongodb import get_db
        db = get_db()
        db.command('ping')
        
        # Check Ollama connection
        import ollama
        ollama.list()
        
        return jsonify({
            'status': 'healthy',
            'timestamp': time.time(),
            'services': {
                'mongodb': 'ok',
                'ollama': 'ok'
            }
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': time.time()
        }), 503

def start_health_server():
    app.run(host='0.0.0.0', port=8080, debug=False)

if __name__ == '__main__':
    start_health_server()
```

## Backup and Recovery

### 1. Database Backup Script
```python
# backup_script.py
import subprocess
import datetime
import os
from pathlib import Path

def backup_mongodb():
    """Create MongoDB backup"""
    backup_dir = Path("backups")
    backup_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = backup_dir / f"mongodb_backup_{timestamp}"
    
    cmd = [
        "mongodump",
        "--host", "localhost:27017",
        "--db", "voice_assistant",
        "--out", str(backup_path)
    ]
    
    subprocess.run(cmd, check=True)
    print(f"Backup created: {backup_path}")

def backup_embeddings():
    """Backup ChromaDB embeddings"""
    import shutil
    backup_dir = Path("backups")
    backup_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    shutil.copytree("embeddings", backup_dir / f"embeddings_backup_{timestamp}")

if __name__ == "__main__":
    backup_mongodb()
    backup_embeddings()
```

## Next Steps

1. **Choose your deployment method** based on your requirements
2. **Set up monitoring** and alerting
3. **Configure backups** for data protection
4. **Implement security measures** appropriate for your environment
5. **Test the deployment** thoroughly before going live

Would you like me to help you implement any specific deployment option or create additional configuration files?
