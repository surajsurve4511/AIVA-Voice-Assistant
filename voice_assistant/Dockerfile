FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-eng \
    poppler-utils \
    libportaudio2 \
    libsndfile1 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# (All dependencies are installed via requirements.txt)

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p logs knowledge_base embeddings temp backups

# Create non-root user for security
RUN useradd -m -s /bin/bash assistant && \
    chown -R assistant:assistant /app

# Switch to non-root user
USER assistant

# Expose port for health checks
EXPOSE 8080

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8080/health || exit 1

# Default command
CMD ["python", "production_start.py"]
