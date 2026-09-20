import os
from pathlib import Path


from dotenv import load_dotenv
# Load environment variables
load_dotenv()

# Project paths
BASE_DIR = Path(__file__).resolve().parent
KNOWLEDGE_BASE_DIR = BASE_DIR / "knowledge_base"
EMBEDDINGS_DIR = BASE_DIR / "embeddings"
TEMP_DIR = BASE_DIR / "temp"

# Create directories if they don't exist
for dir_path in [KNOWLEDGE_BASE_DIR, EMBEDDINGS_DIR, TEMP_DIR]:
    dir_path.mkdir(exist_ok=True)

# MongoDB configuration
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
MONGODB_DB = os.getenv("MONGODB_DB", "voice_assistant")

# Ollama configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = "deepseek-coder-v2:latest"

# Voice configuration
SPEECH_RATE = int(os.getenv("SPEECH_RATE", "200"))
SPEECH_VOLUME = float(os.getenv("SPEECH_VOLUME", "1.0"))

# Document processing
OCR_LANG = os.getenv("OCR_LANG", "eng")

# System access
ENABLE_SCRIPT_EXECUTION = os.getenv("ENABLE_SCRIPT_EXECUTION", "False").lower() == "true"
ENABLE_FILE_ACCESS = os.getenv("ENABLE_FILE_ACCESS", "True").lower() == "true"
RESTRICTED_PATHS = os.getenv("RESTRICTED_PATHS", "").split(",")