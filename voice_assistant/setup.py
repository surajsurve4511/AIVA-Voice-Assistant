import os
import sys
import subprocess
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("setup")

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        logger.error("Python 3.8 or higher is required")
        sys.exit(1)
    logger.info(f"Python version: {sys.version}")

def check_required_tools():
    """Check if required external tools are installed"""
    tools = {
        "MongoDB": "mongod --version",
        "Ollama": "ollama --version",
        "Tesseract OCR": "tesseract --version"
    }
    
    for tool_name, command in tools.items():
        try:
            subprocess.run(command, shell=True, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            logger.info(f"{tool_name} is installed")
        except subprocess.CalledProcessError:
            logger.warning(f"{tool_name} is not installed or not in PATH")
        except Exception as e:
            logger.warning(f"Could not check {tool_name}: {str(e)}")

def install_requirements():
    """Install Python dependencies"""
    requirements_file = Path(__file__).parent / "requirements.txt"
    if not requirements_file.exists():
        logger.error("requirements.txt not found")
        return False
    
    try:
        logger.info("Installing Python dependencies...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(requirements_file)], check=True)
        logger.info("Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to install dependencies: {str(e)}")
        return False
    except Exception as e:
        logger.error(f"An error occurred during dependency installation: {str(e)}")
        return False

def create_directories():
    """Create necessary directories"""
    directories = [
        "knowledge_base",
        "embeddings",
        "temp",
        "database",
        "voice",
        "llm",
        "extractors",
        "utils"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        logger.info(f"Created directory: {directory}")

def create_env_file():
    """Create .env file if it doesn't exist"""
    env_file = Path(__file__).parent / ".env"
    
    if not env_file.exists():
        with open(env_file, "w") as f:
            f.write("""# MongoDB configuration
MONGODB_URI=mongodb://localhost:27017
MONGODB_DB=voice_assistant

# Ollama configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=deepseek-coder-v2

# Voice configuration
SPEECH_RATE=175
SPEECH_VOLUME=1.0

# Document processing
OCR_LANG=eng

# System access
ENABLE_SCRIPT_EXECUTION=True
ENABLE_FILE_ACCESS=True
# Comma-separated list of restricted paths
RESTRICTED_PATHS=C:\\Windows\\System32,C:\\Program Files
""")
        logger.info(".env file created")
    else:
        logger.info(".env file already exists")

def setup_ollama_model():
    """Check if the model is already pulled or pull it"""
    try:
        logger.info("Checking if deepseek-coder-v2 model is already pulled...")
        result = subprocess.run(
            ["ollama", "list"], 
            check=True, 
            stdout=subprocess.PIPE, 
            text=True
        )
        
        if "deepseek-coder-v2" in result.stdout:
            logger.info("deepseek-coder-v2 model is already pulled")
        else:
            logger.info("Pulling deepseek-coder-v2 model...")
            subprocess.run(["ollama", "pull", "deepseek-coder-v2"], check=True)
            logger.info("Model pulled successfully")
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to check or pull Ollama model: {str(e)}")
    except Exception as e:
        logger.error(f"An error occurred: {str(e)}")

def main():
    """Main setup function"""
    logger.info("Starting setup...")
    
    check_python_version()
    check_required_tools()
    create_directories()
    create_env_file()
    
    if install_requirements():
        setup_ollama_model()
        
        logger.info("""
Setup completed!

To start the voice assistant:
  python main.py

To watch knowledge base directory for changes:
  python main.py --watch

To process a directory of documents:
  python main.py --process-dir PATH_TO_DIRECTORY
""")
    else:
        logger.error("Setup failed")

if __name__ == "__main__":
    main()