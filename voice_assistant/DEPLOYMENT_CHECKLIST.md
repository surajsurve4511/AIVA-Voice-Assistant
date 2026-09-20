# 🚀 Voice Assistant Deployment Checklist

## Pre-Deployment Setup

### ✅ System Requirements
- [ ] Python 3.11+ installed
- [ ] MongoDB installed and running
- [ ] Ollama installed and running
- [ ] Required models downloaded:
  - [ ] deepseek-coder-v2:latest
  - [ ] nomic-embed-text:latest

### ✅ Dependencies
- [ ] All Python packages installed (`pip install -r requirements.txt`)
- [ ] System dependencies installed:
  - [ ] Tesseract OCR
  - [ ] Poppler (for PDF processing)
  - [ ] PortAudio (for voice features)

## Deployment Options

### Option 1: Local Production (Recommended for testing)

#### Steps:
1. **Configure Environment**
   ```bash
   cp .env.production .env
   # Edit .env with your specific settings
   ```

2. **Test the Setup**
   ```bash
   python test_setup.py
   python test_basic.py
   ```

3. **Run in Production Mode**
   ```bash
   python production_start.py
   ```

4. **Verify Health Check**
   - Open browser: `http://localhost:8080/health`
   - Should return: `{"status": "healthy"}`

### Option 2: Windows Service

#### Steps:
1. **Install NSSM**
   - Download from: https://nssm.cc/download
   - Extract and add to PATH

2. **Install Service**
   ```cmd
   install_service.bat
   ```

3. **Start Service**
   ```cmd
   nssm start VoiceAssistant
   ```

### Option 3: Docker Deployment

#### Steps:
1. **Build and Start**
   ```bash
   docker-compose up -d
   ```

2. **Check Status**
   ```bash
   docker-compose ps
   docker-compose logs voice_assistant
   ```

3. **Health Check**
   ```bash
   curl http://localhost:8080/health
   ```

### Option 4: Cloud Deployment

#### AWS EC2:
1. Launch EC2 instance (t3.medium recommended)
2. Install Docker and Docker Compose
3. Clone repository and run `docker-compose up -d`
4. Configure security groups for ports 8080, 27017, 11434

#### Azure:
1. Use Azure Container Instances
2. Deploy using `azure-deployment.yml`
3. Configure Azure Cosmos DB for MongoDB

## Security Configuration

### ✅ Production Security
- [ ] Change default passwords in `.env.production`
- [ ] Disable script execution: `ENABLE_SCRIPT_EXECUTION=false`
- [ ] Configure restricted paths
- [ ] Set up SSL/TLS certificates
- [ ] Configure firewall rules

### ✅ Database Security
- [ ] Enable MongoDB authentication
- [ ] Use strong passwords
- [ ] Limit network access
- [ ] Enable database backups

## Monitoring and Maintenance

### ✅ Logging
- [ ] Check logs in `/logs` directory
- [ ] Set up log rotation
- [ ] Configure log aggregation (optional)

### ✅ Backups
- [ ] Run initial backup: `python backup_script.py`
- [ ] Schedule automated backups
- [ ] Test backup restoration

### ✅ Health Monitoring
- [ ] Set up health check monitoring
- [ ] Configure alerting for downtime
- [ ] Monitor resource usage

## Testing Checklist

### ✅ Functional Tests
- [ ] Basic chat functionality
- [ ] Document processing
- [ ] Knowledge base queries
- [ ] Script generation (if enabled)

### ✅ Performance Tests
- [ ] Response time under load
- [ ] Memory usage
- [ ] Concurrent user handling

### ✅ Security Tests
- [ ] Input validation
- [ ] File upload restrictions
- [ ] Authentication (if implemented)

## Troubleshooting

### Common Issues:
1. **Ollama Connection Failed**
   - Check if Ollama service is running
   - Verify OLLAMA_BASE_URL in config

2. **MongoDB Connection Failed**
   - Ensure MongoDB is running
   - Check connection string

3. **Import Errors**
   - Verify all dependencies installed
   - Check Python version compatibility

4. **Memory Issues**
   - Monitor RAM usage
   - Consider model size vs available memory

## Post-Deployment

### ✅ Final Steps
- [ ] Test all functionality
- [ ] Set up monitoring dashboards
- [ ] Document any customizations
- [ ] Train users on the system
- [ ] Plan regular maintenance schedule

## Quick Commands

### Start Services:
```bash
# Start MongoDB
net start MongoDB

# Start Ollama
ollama serve

# Start Voice Assistant
python production_start.py
```

### Check Status:
```bash
# Health check
curl http://localhost:8080/health

# View logs
tail -f logs/voice_assistant.log

# Check processes
tasklist | findstr "python ollama mongo"
```

### Backup:
```bash
# Create backup
python backup_script.py

# List backups
dir backups
```

---

**Need Help?** Check the logs in `/logs` directory or run the test scripts for diagnostics.
